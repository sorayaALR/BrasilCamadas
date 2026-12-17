"""Leitura dos arquivos municipais de divulgação do IDEB do Inep."""

from __future__ import annotations

from pathlib import Path
import unicodedata
from typing import Any

import pandas as pd


IDEB_REFERENCE_YEAR = 2025
IDEB_HEADER_ROW = 9
IDEB_SOURCE_URL = (
    "https://www.gov.br/inep/pt-br/areas-de-atuacao/"
    "pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025"
)

IDEB_DOWNLOAD_URLS = {
    "anos_iniciais": "https://download.inep.gov.br/ideb/resultados/divulgacao_anos_iniciais_municipios_2025.zip",
    "anos_finais": "https://download.inep.gov.br/ideb/resultados/divulgacao_anos_finais_municipios_2025.zip",
}

STAGE_TO_FIELD = {
    "anos_iniciais": "ideb_anos_iniciais",
    "anos_finais": "ideb_anos_finais",
}


def _text(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def _ascii(value: Any) -> str:
    text = _text(value).replace("�", "ú")
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()


def parse_ibge_code(value: Any) -> str | None:
    """Normaliza o código IBGE que costuma chegar como número no XLSX."""

    if pd.isna(value):
        return None
    if isinstance(value, float) and value.is_integer():
        text = str(int(value))
    else:
        text = _text(value)
        if text.endswith(".0") and text[:-2].isdigit():
            text = text[:-2]
    if not text.isdigit() or len(text) > 7:
        return None
    return text.zfill(7)


def parse_ideb(value: Any) -> float | None:
    if pd.isna(value):
        return None
    text = _text(value)
    if not text or text in {"-", ".", ".."}:
        return None
    try:
        return float(text.replace(",", "."))
    except ValueError as error:
        raise ValueError(f"Nota IDEB inválida: {value!r}") from error


def is_public_network(value: Any) -> bool:
    """Identifica a linha agregada da rede pública, inclusive com mojibake."""

    normalized = _ascii(value).replace("�", "u")
    return normalized in {"publica", "publica total", "rede publica"} or "publica" in normalized


def _require_columns(frame: pd.DataFrame, path: Path) -> None:
    required = {"SG_UF", "CO_MUNICIPIO", "NO_MUNICIPIO", "REDE"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes em {path.name}: {', '.join(sorted(missing))}")
    if not any(str(column).startswith("VL_OBSERVADO_") for column in frame.columns):
        raise ValueError(f"Coluna de nota IDEB não encontrada em {path.name}.")


def normalize_ideb_file(path: Path, stage: str) -> pd.DataFrame:
    """Extrai a linha da rede pública e o IDEB da edição escolhida."""

    if stage not in STAGE_TO_FIELD:
        raise ValueError(f"Etapa IDEB não suportada: {stage}")
    frame = pd.read_excel(path, sheet_name=0, header=IDEB_HEADER_ROW, dtype=object)
    frame.columns = [str(column).strip() for column in frame.columns]
    _require_columns(frame, path)

    public = frame[frame["REDE"].map(is_public_network)].copy()
    if public.empty:
        raise ValueError(f"Nenhuma linha da rede pública encontrada em {path.name}.")

    public["cod_municipio_ibge"] = public["CO_MUNICIPIO"].map(parse_ibge_code)
    public = public.dropna(subset=["cod_municipio_ibge"])
    if public["cod_municipio_ibge"].duplicated().any():
        duplicates = public.loc[public["cod_municipio_ibge"].duplicated(), "cod_municipio_ibge"].tolist()
        raise ValueError(f"Códigos municipais duplicados no IDEB público: {duplicates[:5]}")

    value_field = STAGE_TO_FIELD[stage]
    result = pd.DataFrame(
        {
            "cod_municipio_ibge": public["cod_municipio_ibge"].astype("string"),
            "nome_municipio_ideb": public["NO_MUNICIPIO"].map(_text),
            "sigla_uf_ideb": public["SG_UF"].map(_text),
            "rede_ideb": public["REDE"].map(_text),
            value_field: public[next(column for column in public.columns if str(column).startswith("VL_OBSERVADO_"))].map(parse_ideb),
            "ideb_ano_referencia": IDEB_REFERENCE_YEAR,
            "fonte_arquivo_ideb": path.name,
        }
    )
    result["flag_ideb_sem_dado"] = result[value_field].isna()
    return result.reset_index(drop=True)


def build_ideb_municipality_table(files_by_stage: dict[str, Path]) -> pd.DataFrame:
    """Combina etapas em uma linha por município sem criar médias artificiais."""

    frames = [normalize_ideb_file(path, stage) for stage, path in files_by_stage.items()]
    if not frames:
        raise ValueError("Nenhum arquivo IDEB foi informado.")

    result = frames[0]
    for frame in frames[1:]:
        overlap = (set(result.columns) & set(frame.columns)) - {"cod_municipio_ibge"}
        frame = frame.drop(columns=sorted(overlap), errors="ignore")
        result = result.merge(frame, on="cod_municipio_ibge", how="outer", validate="one_to_one")

    value_fields = [field for field in STAGE_TO_FIELD.values() if field in result.columns]
    result["qtd_etapas_ideb"] = result[value_fields].notna().sum(axis=1)
    result["flag_ideb_sem_dado"] = result["qtd_etapas_ideb"].eq(0)
    result["ideb_ano_referencia"] = IDEB_REFERENCE_YEAR
    result["fonte_dataset_ideb"] = f"Inep - IDEB municipal {IDEB_REFERENCE_YEAR}"
    return result.sort_values("cod_municipio_ibge").reset_index(drop=True)
