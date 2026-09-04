"""Consolida os indicadores municipais de água e esgoto do SNIS."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from brasilcamadas.snis2022 import (  # noqa: E402
    SELECTED_INDICATORS,
    SNIS_AE_URL,
    build_censo_snis_mart,
    build_municipality_summary,
    read_indicator_file,
    write_metadata,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "staging" / "snis" / "agua_esgoto_2022" / "Planilhas_AE2022",
        help="Diretório extraído com as planilhas do SNIS-AE.",
    )
    parser.add_argument(
        "--censo-csv",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "ibge" / "censo_2022_municipio.csv",
    )
    parser.add_argument(
        "--provider-output",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "snis" / "snis_agua_esgoto_prestador.csv",
    )
    parser.add_argument(
        "--municipality-output",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "snis" / "snis_agua_esgoto_municipio.csv",
    )
    parser.add_argument(
        "--mart-output",
        type=Path,
        default=PROJECT_ROOT / "data" / "marts" / "municipios_censo_snis.csv",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    files = sorted(path for path in args.input_dir.rglob("*.xls") if "Indicadores" in path.name)
    if not files:
        raise FileNotFoundError(f"Nenhum arquivo de indicadores encontrado em {args.input_dir}")

    censo = pd.read_csv(args.censo_csv, dtype={"cod_municipio_ibge": "string"})
    censo_lookup = {
        code[:6]: code
        for code in censo["cod_municipio_ibge"].dropna().astype(str)
    }
    records: list[dict[str, object]] = []
    file_failures: list[dict[str, str]] = []
    for path in files:
        try:
            records.extend(read_indicator_file(path, censo_lookup))
        except Exception as error:  # mantém o nome do arquivo para diagnóstico
            file_failures.append({"arquivo": path.name, "erro": str(error)})

    if file_failures:
        details = "; ".join(f"{item['arquivo']}: {item['erro']}" for item in file_failures)
        raise RuntimeError(f"Falha ao processar {len(file_failures)} arquivo(s): {details}")

    provider = pd.DataFrame(records)
    if provider.empty:
        raise ValueError("Nenhum registro municipal válido foi extraído do SNIS.")

    summary = build_municipality_summary(provider)
    mart = build_censo_snis_mart(args.censo_csv, summary)

    args.provider_output.parent.mkdir(parents=True, exist_ok=True)
    args.municipality_output.parent.mkdir(parents=True, exist_ok=True)
    args.mart_output.parent.mkdir(parents=True, exist_ok=True)
    provider.to_csv(args.provider_output, index=False, encoding="utf-8")
    summary.to_csv(args.municipality_output, index=False, encoding="utf-8")
    mart.to_csv(args.mart_output, index=False, encoding="utf-8")

    metadata = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "fonte": SNIS_AE_URL,
        "ano_referencia": 2022,
        "ano_publicacao": 2023,
        "arquivos_processados": len(files),
        "indicadores_selecionados": list(SELECTED_INDICATORS),
        "linhas_com_valor_por_indicador": {
            field_name: int(provider[field_name].notna().sum())
            for field_name in SELECTED_INDICATORS.values()
        },
        "linhas_com_valor_fora_faixa": int(provider["flag_valores_fora_faixa"].sum()),
        "linhas_prestador": int(len(provider)),
        "municipios_snis": int(summary["cod_municipio_ibge"].notna().sum()),
        "municipios_com_ambiguidade": int(summary["flag_valores_ambiguos"].sum()),
        "municipios_com_valor_fora_faixa": int(summary["flag_valores_fora_faixa"].sum()),
        "municipios_censo": int(len(censo)),
        "municipios_mart": int(len(mart)),
        "municipios_mart_com_snis": int((mart["_merge_snis"] == "encontrado").sum()),
    }
    write_metadata(args.mart_output.with_suffix(".metadata.json"), metadata)

    print(f"[OK] Arquivos processados: {len(files)}")
    print(f"[OK] Linhas no nível de prestador: {len(provider)}")
    print(f"[OK] Municípios no resumo SNIS: {summary['cod_municipio_ibge'].notna().sum()}")
    print(f"[OK] Municípios do Censo com SNIS: {(mart['_merge_snis'] == 'encontrado').sum()}")
    print(f"[OK] Municípios com valores ambíguos: {summary['flag_valores_ambiguos'].sum()}")
    print(f"[OK] Mart: {args.mart_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
