"""Agregação municipal do cadastro de estabelecimentos do CNES."""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path
from typing import Any, Iterator
import zipfile

import pandas as pd


CNES_URL = "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/CNES/cnes_estabelecimentos_json.zip"
CNES_SOURCE_URL = "https://dadosabertos.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude"
CNES_PERIOD = "2026-08"
UBS_UNIT_TYPES = {"1", "01", "2", "02"}


def parse_cnes_municipality_code(value: Any) -> str | None:
    """Normaliza o código de município do CNES (normalmente seis dígitos)."""

    if value is None:
        return None
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return None
    if text.endswith(".0") and text[:-2].isdigit():
        text = text[:-2]
    if not text.isdigit() or len(text) != 6:
        return None
    return text


def is_basic_unit(unit_type: Any) -> bool:
    value = str(unit_type).strip()
    return value in UBS_UNIT_TYPES


def iter_json_array(path: Path, chunk_size: int = 8 * 1024 * 1024) -> Iterator[dict[str, Any]]:
    """Lê um JSON de array em streaming para não duplicar um arquivo grande na memória."""

    decoder = json.JSONDecoder()
    buffer = ""
    started = False
    finished = False
    with path.open("r", encoding="utf-8-sig") as source:
        while not finished:
            chunk = source.read(chunk_size)
            if chunk:
                buffer += chunk
            elif not buffer:
                break

            while True:
                buffer = buffer.lstrip()
                if not started:
                    if not buffer:
                        break
                    if buffer[0] != "[":
                        raise ValueError(f"O arquivo CNES não contém um array JSON: {path.name}")
                    buffer = buffer[1:]
                    started = True

                buffer = buffer.lstrip()
                if buffer.startswith("]"):
                    finished = True
                    break
                if buffer.startswith(","):
                    buffer = buffer[1:]
                    buffer = buffer.lstrip()
                if not buffer:
                    break
                try:
                    item, end = decoder.raw_decode(buffer)
                except json.JSONDecodeError:
                    break
                if not isinstance(item, dict):
                    raise ValueError("Registro CNES inesperado: era esperado um objeto JSON.")
                yield item
                buffer = buffer[end:]

            if not chunk:
                if not finished:
                    raise ValueError(f"Array JSON incompleto no arquivo CNES: {path.name}")
                break


def build_cnes_municipality_summary(
    input_json: Path,
    censo_lookup: dict[str, str],
    *,
    reference_period: str = CNES_PERIOD,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Conta estabelecimentos e unidades básicas por município IBGE de sete dígitos."""

    frame = pd.read_json(input_json, dtype=False)
    frame["cod_municipio_cnes_6"] = frame.get("CO_IBGE", pd.Series(dtype=object)).map(parse_cnes_municipality_code)
    frame["cod_municipio_ibge"] = frame["cod_municipio_cnes_6"].map(censo_lookup)
    valid = frame.dropna(subset=["cod_municipio_ibge"]).copy()
    valid["is_basic_unit"] = frame.loc[valid.index, "TP_UNIDADE"].map(is_basic_unit)
    grouped = valid.groupby("cod_municipio_ibge", as_index=False).agg(
        nome_municipio_cnes=("NO_FANTASIA", lambda values: next((str(value).strip() for value in values if pd.notna(value) and str(value).strip()), "")),
        sigla_uf_cnes=("CO_UF", lambda values: next((str(value).strip() for value in values if pd.notna(value) and str(value).strip()), "")),
        qtd_estabelecimentos_saude=("cod_municipio_cnes_6", "size"),
        qtd_unidades_basicas=("is_basic_unit", "sum"),
    )
    grouped["periodo_referencia_cnes"] = reference_period
    grouped["fonte_dataset_cnes"] = "Ministério da Saúde - CNES estabelecimentos"
    grouped["data_extracao_cnes"] = date.today().isoformat()
    rows = grouped.to_dict(orient="records")
    stats = {
        "registros_lidos": int(len(frame)),
        "registros_com_codigo": int(valid["cod_municipio_ibge"].notna().sum()),
        "registros_sem_match_censo": int(frame["cod_municipio_cnes_6"].notna().sum() - valid["cod_municipio_ibge"].notna().sum()),
    }
    return rows, stats


def extract_cnes_zip(zip_path: Path, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        candidates = [name for name in archive.namelist() if name.lower().endswith(".json")]
        if len(candidates) != 1:
            raise ValueError(f"Esperado um JSON dentro do ZIP CNES; encontrados: {candidates}")
        output = destination / Path(candidates[0]).name
        with archive.open(candidates[0]) as source, output.open("wb") as target:
            target.write(source.read())
    return output
