"""Agregação municipal dos microdados públicos do SIM/MS."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any

import pandas as pd


SIM_SOURCE_URL = "https://dadosabertos.saude.gov.br/dataset/sim"
SIM_DOWNLOAD_URL = "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SIM/csv/Mortalidade_Geral_2023_csv.zip"
SIM_REFERENCE_YEAR = 2023


def _text(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip().upper()


def _cause_code(value: Any) -> str:
    return re.sub(r"[^A-Z0-9]", "", _text(value))


def _normalize_column_name(value: Any) -> str:
    """Normaliza cabeçalhos do CSV, que variam entre maiúsculas e minúsculas."""

    return str(value).strip().lstrip("\ufeff").upper()


def _resolve_sim_columns(input_csv: Path) -> dict[str, str]:
    """Encontra as colunas essenciais sem depender da caixa usada pela fonte."""

    header = pd.read_csv(
        input_csv,
        sep=";",
        encoding="latin1",
        nrows=0,
    )
    available = {_normalize_column_name(column): str(column) for column in header.columns}
    required = {"TIPOBITO", "CODMUNRES", "CAUSABAS"}
    missing = sorted(required - set(available))
    if missing:
        raise ValueError(
            "Colunas obrigatórias ausentes no SIM: " + ", ".join(missing)
        )
    return {name: available[name] for name in required}


def is_external_cause(value: Any) -> bool:
    return bool(re.match(r"^[VWXY][0-9]{2}", _cause_code(value)))


def is_aggression(value: Any) -> bool:
    code = _cause_code(value)
    return bool(re.match(r"^(X(?:8[5-9]|9[0-9])|Y0[0-9]|Y3[5-6])", code))


def is_traffic_accident(value: Any) -> bool:
    return bool(re.match(r"^V[0-9]{2}", _cause_code(value)))


def _normalize_residence_code(value: Any, censo_lookup: dict[str, str]) -> str | None:
    if pd.isna(value):
        return None
    text = str(value).strip()
    if text.endswith(".0") and text[:-2].isdigit():
        text = text[:-2]
    if not text.isdigit():
        return None
    if len(text) == 7:
        return text
    if len(text) == 6:
        return censo_lookup.get(text)
    return None


def aggregate_sim_municipal(
    input_csv: Path,
    censo_lookup: dict[str, str],
    *,
    chunksize: int = 100_000,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Conta óbitos não fetais e recortes de causas por município.

    O local de residência é usado, o que evita misturar município de ocorrência
    com município de residência. Causas externas, agressões e trânsito são
    classificações descritivas baseadas na causa básica CID-10.
    """

    source_columns = _resolve_sim_columns(input_csv)
    aggregated: list[pd.DataFrame] = []
    rows_read = 0
    rows_non_fetal = 0
    for chunk in pd.read_csv(
        input_csv,
        sep=";",
        encoding="latin1",
        dtype=object,
        usecols=list(source_columns.values()),
        chunksize=chunksize,
        na_values=["", " ", "NA"],
    ):
        chunk = chunk.rename(columns={source: name for name, source in source_columns.items()})
        rows_read += len(chunk)
        non_fetal = chunk[chunk["TIPOBITO"].astype("string").eq("2")].copy()
        rows_non_fetal += len(non_fetal)
        if non_fetal.empty:
            continue
        non_fetal["cod_municipio_ibge"] = non_fetal["CODMUNRES"].map(
            lambda value: _normalize_residence_code(value, censo_lookup)
        )
        non_fetal = non_fetal.dropna(subset=["cod_municipio_ibge"])
        if non_fetal.empty:
            continue
        causes = non_fetal["CAUSABAS"]
        non_fetal["qtd_obitos_total"] = 1
        non_fetal["qtd_obitos_causas_externas"] = causes.map(is_external_cause).astype(int)
        non_fetal["qtd_obitos_agressoes"] = causes.map(is_aggression).astype(int)
        non_fetal["qtd_obitos_transito"] = causes.map(is_traffic_accident).astype(int)
        aggregated.append(
            non_fetal.groupby("cod_municipio_ibge", as_index=False)[
                [
                    "qtd_obitos_total",
                    "qtd_obitos_causas_externas",
                    "qtd_obitos_agressoes",
                    "qtd_obitos_transito",
                ]
            ].sum()
        )

    if not aggregated:
        raise ValueError(f"Nenhum óbito não fetal com município válido foi encontrado em {input_csv.name}.")
    result = (
        pd.concat(aggregated, ignore_index=True)
        .groupby("cod_municipio_ibge", as_index=False)[
            [
                "qtd_obitos_total",
                "qtd_obitos_causas_externas",
                "qtd_obitos_agressoes",
                "qtd_obitos_transito",
            ]
        ]
        .sum()
    )
    result["ano_referencia_sim"] = SIM_REFERENCE_YEAR
    result["fonte_dataset_sim"] = "Ministério da Saúde - SIM Mortalidade Geral"
    return result, {
        "registros_lidos": rows_read,
        "registros_nao_fetais": rows_non_fetal,
        "municipios_agregados": len(result),
    }
