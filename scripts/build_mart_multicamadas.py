"""Integra Censo, SNIS, IDEB, CNES e Sinesp em uma tabela municipal."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE_MART = PROJECT_ROOT / "data" / "marts" / "municipios_censo_snis.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-mart", type=Path, default=BASE_MART)
    parser.add_argument(
        "--ideb-csv", type=Path, default=PROJECT_ROOT / "data" / "curated" / "educacao" / "ideb_2025_municipio.csv"
    )
    parser.add_argument(
        "--cnes-csv", type=Path, default=PROJECT_ROOT / "data" / "curated" / "saude" / "cnes_municipio.csv"
    )
    parser.add_argument(
        "--sinesp-csv", type=Path, default=PROJECT_ROOT / "data" / "curated" / "seguranca" / "sinesp_municipio.csv"
    )
    parser.add_argument(
        "--sim-csv", type=Path, default=PROJECT_ROOT / "data" / "curated" / "saude" / "sim_municipio_2023.csv"
    )
    parser.add_argument(
        "--output", type=Path, default=PROJECT_ROOT / "data" / "marts" / "municipios_brasil_camadas.csv"
    )
    return parser


def _read_optional(path: Path, label: str) -> pd.DataFrame | None:
    if not path.exists():
        print(f"[AVISO] {label} ausente; o mart seguirá sem esta dimensão: {path}")
        return None
    frame = pd.read_csv(path, dtype={"cod_municipio_ibge": "string"})
    if frame["cod_municipio_ibge"].duplicated().any():
        raise ValueError(f"{label} possui códigos municipais duplicados: {path}")
    return frame


def _row_mean(frame: pd.DataFrame, fields: list[str]) -> pd.Series:
    available = [field for field in fields if field in frame.columns]
    if not available:
        return pd.Series(pd.NA, index=frame.index, dtype="Float64")
    values = frame[available].apply(pd.to_numeric, errors="coerce")
    return values.mean(axis=1, skipna=True).where(values.notna().any(axis=1))


def add_cross_dimension_metrics(mart: pd.DataFrame) -> pd.DataFrame:
    """Cria medidas derivadas para comparar indicadores municipais diretamente."""

    population = pd.to_numeric(mart["populacao_total"], errors="coerce")
    establishments = pd.to_numeric(mart.get("qtd_estabelecimentos_saude"), errors="coerce")
    mart["estabelecimentos_saude_10k"] = (establishments / population * 10_000).where(population.gt(0))
    mart["ideb_medio_etapas"] = _row_mean(mart, ["ideb_anos_iniciais", "ideb_anos_finais"])
    mart["saneamento_medio"] = _row_mean(
        mart, ["pct_atendimento_total_agua", "pct_atendimento_total_esgoto_ref_agua"]
    )
    mart["diferenca_agua_esgoto_pp"] = (
        pd.to_numeric(mart.get("pct_atendimento_total_agua"), errors="coerce")
        - pd.to_numeric(mart.get("pct_atendimento_total_esgoto_ref_agua"), errors="coerce")
    )
    return mart


def main() -> int:
    args = build_parser().parse_args()
    mart = pd.read_csv(args.base_mart, dtype={"cod_municipio_ibge": "string"})
    if mart["cod_municipio_ibge"].duplicated().any():
        raise ValueError("O mart base possui códigos municipais duplicados.")

    joins = {
        "ideb": _read_optional(args.ideb_csv, "IDEB"),
        "cnes": _read_optional(args.cnes_csv, "CNES"),
        "sinesp": _read_optional(args.sinesp_csv, "Sinesp"),
        "sim": _read_optional(args.sim_csv, "SIM/Mortalidade"),
    }
    coverage: dict[str, int] = {}
    for label, frame in joins.items():
        if frame is None:
            continue
        extra_columns = [column for column in frame.columns if column != "cod_municipio_ibge"]
        overlap = sorted(set(mart.columns) & set(extra_columns))
        if overlap:
            frame = frame.drop(columns=overlap)
        mart = mart.merge(frame, on="cod_municipio_ibge", how="left", validate="one_to_one")
        coverage[label] = int(mart[extra_columns[0]].notna().sum()) if extra_columns else 0

    if "qtd_estabelecimentos_saude" not in mart:
        mart["qtd_estabelecimentos_saude"] = pd.NA
    if "qtd_unidades_basicas" not in mart:
        mart["qtd_unidades_basicas"] = pd.NA
    if "qtd_homicidio_doloso" in mart:
        mart["taxa_homicidio_doloso_100k"] = (
            pd.to_numeric(mart["qtd_homicidio_doloso"], errors="coerce")
            / pd.to_numeric(mart["populacao_total"], errors="coerce")
            * 100_000
        )
    else:
        mart["taxa_homicidio_doloso_100k"] = pd.NA

    population = pd.to_numeric(mart["populacao_total"], errors="coerce")
    for count_field, rate_field in [
        ("qtd_obitos_total", "taxa_mortalidade_100k"),
        ("qtd_obitos_agressoes", "taxa_mortalidade_agressoes_100k"),
        ("qtd_obitos_transito", "taxa_mortalidade_transito_100k"),
    ]:
        if count_field in mart:
            mart[rate_field] = (
                pd.to_numeric(mart[count_field], errors="coerce") / population * 100_000
            ).where(population.gt(0))
        else:
            mart[rate_field] = pd.NA

    mart = add_cross_dimension_metrics(mart)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    mart.to_csv(args.output, index=False, encoding="utf-8")
    metadata = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "base_mart": str(args.base_mart),
        "output": str(args.output),
        "municipios": int(len(mart)),
        "cobertura_por_dimensao": coverage,
        "dimensoes_ausentes": [label for label, frame in joins.items() if frame is None],
        "indicadores_derivados": [
            "taxa_homicidio_doloso_100k",
            "taxa_mortalidade_100k",
            "taxa_mortalidade_agressoes_100k",
            "taxa_mortalidade_transito_100k",
            "estabelecimentos_saude_10k",
            "ideb_medio_etapas",
            "diferenca_agua_esgoto_pp",
        ],
    }
    args.output.with_suffix(".metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[OK] Municípios no mart: {len(mart)}")
    print(f"[OK] Cobertura por dimensão: {coverage}")
    print(f"[OK] Saída: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
