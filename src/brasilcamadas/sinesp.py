"""Normalização do arquivo municipal de indicadores do Sinesp/DNSP."""

from __future__ import annotations

from pathlib import Path
import re
import unicodedata
from difflib import get_close_matches
from typing import Any

import pandas as pd


SINESP_SOURCE_URL = (
    "https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/"
    "estatistica/dados-nacionais-1/dnsp-base-de-dados"
)
SINESP_MUNICIPAL_DOWNLOAD_URL = (
    "https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/"
    "estatistica/download/dnsp-base-de-dados/bancovde-2022.xlsx/@@download/file"
)


def _text(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def normalize_label(value: Any) -> str:
    text = unicodedata.normalize("NFKD", _text(value))
    text = "".join(char for char in text if not unicodedata.combining(char)).lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _compact_label(value: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", normalize_label(value))


def _label_variants(value: Any) -> set[str]:
    text = _text(value)
    variants = {text}
    if "�" in text:
        variants.update(text.replace("�", replacement) for replacement in "AEIOU")
    try:
        if "Ã" in text or "Â" in text:
            variants.add(text.encode("latin1").decode("utf-8"))
    except UnicodeError:
        pass
    return variants


def _municipality_name_variants(value: Any) -> set[str]:
    """Gera chaves para nomes com caracteres corrompidos no XLSX público."""

    return {
        _compact_label(variant.upper())
        for variant in _label_variants(value)
        if _compact_label(variant)
    }


def _canonical_security_event(value: Any, event_map: dict[str, str]) -> str | None:
    for variant in _municipality_name_variants(value):
        if variant in event_map:
            return variant
    for variant in _municipality_name_variants(value):
        close = get_close_matches(variant, event_map, n=1, cutoff=0.9)
        if close:
            return close[0]
    return None


def build_municipality_name_lookup(censo_frame: pd.DataFrame) -> dict[tuple[str, str], str]:
    """Cria uma chave (UF, nome normalizado) para o código IBGE de sete dígitos."""

    lookup: dict[tuple[str, str], str] = {}
    for row in censo_frame.itertuples(index=False):
        code = _text(getattr(row, "cod_municipio_ibge", ""))
        uf = _text(getattr(row, "sigla_uf", "")).upper()
        if not code or not uf:
            continue
        for name_key in _municipality_name_variants(getattr(row, "nome_municipio", "")):
            lookup[(uf, name_key)] = code
    return lookup


def parse_municipality_code(value: Any, censo_lookup: dict[str, str] | None = None) -> str | None:
    text = _text(value)
    if text.endswith(".0") and text[:-2].isdigit():
        text = text[:-2]
    if not text.isdigit() or len(text) not in {6, 7}:
        return None
    if len(text) == 7:
        return text
    return (censo_lookup or {}).get(text)


def parse_count(value: Any) -> float | None:
    if pd.isna(value):
        return None
    text = _text(value)
    if not text or text in {"-", ".", "..", "na", "n/a"}:
        return None
    text = text.replace(" ", "")
    try:
        if "," in text and "." in text:
            text = text.replace(".", "").replace(",", ".")
        elif "," in text:
            text = text.replace(",", ".")
        return float(text)
    except ValueError as error:
        raise ValueError(f"Quantidade Sinesp inválida: {value!r}") from error


def _find_header_row(raw: pd.DataFrame) -> int:
    for index in range(min(20, len(raw))):
        labels = {normalize_label(value) for value in raw.iloc[index].tolist()}
        has_municipality = any("municipio" in label or "cidade" in label for label in labels)
        has_indicator = any("homicid" in label or "estupro" in label or "veiculo" in label for label in labels)
        if has_municipality and has_indicator:
            return index
    raise ValueError("Cabeçalho municipal do Sinesp não encontrado.")


def _find_long_header_row(raw: pd.DataFrame) -> int | None:
    for index in range(min(20, len(raw))):
        labels = {normalize_label(value) for value in raw.iloc[index].tolist()}
        if {"uf", "municipio", "evento"}.issubset(labels):
            return index
    return None


def _resolve_name_code(
    municipality: Any,
    uf: Any,
    censo_names: dict[tuple[str, str], str],
) -> str | None:
    uf_key = _text(uf).upper()
    for name_key in _municipality_name_variants(municipality):
        code = censo_names.get((uf_key, name_key))
        if code:
            return code

    variants = _municipality_name_variants(municipality)
    if any(variant in {"naoinformado", "naoinformada"} for variant in variants):
        return None
    candidates = {
        name_key: code
        for (candidate_uf, name_key), code in censo_names.items()
        if candidate_uf == uf_key
    }
    for name_key in variants:
        close = get_close_matches(name_key, candidates, n=1, cutoff=0.9)
        if close:
            return candidates[close[0]]
    return None


def _normalize_long_security_file(
    path: Path,
    raw: pd.DataFrame,
    header_row: int,
    censo_names: dict[tuple[str, str], str],
    *,
    reference_year: int | None,
) -> pd.DataFrame:
    """Normaliza o BancoVDE, publicado como tabela mensal longa."""

    frame = pd.read_excel(path, sheet_name=0, header=header_row, dtype=object)
    frame.columns = [str(column).strip() for column in frame.columns]
    columns_by_label = {normalize_label(column): column for column in frame.columns}
    uf_column = columns_by_label.get("uf")
    name_column = columns_by_label.get("municipio")
    event_column = columns_by_label.get("evento")
    date_column = columns_by_label.get("data referencia")
    victim_column = columns_by_label.get("total vitima")
    total_column = columns_by_label.get("total")
    required = {
        "uf": uf_column,
        "municipio": name_column,
        "evento": event_column,
        "total_vitima": victim_column,
        "total": total_column,
    }
    missing = sorted(name for name, column in required.items() if column is None)
    if missing:
        raise ValueError(
            f"Colunas obrigatórias ausentes no BancoVDE {path.name}: {', '.join(missing)}"
        )

    if date_column is not None and reference_year is not None:
        years = pd.to_datetime(frame[date_column], errors="coerce").dt.year
        filtered = frame[years.eq(reference_year)].copy()
        if not filtered.empty:
            frame = filtered

    event_map = {
        "homicidiodoloso": "qtd_homicidio_doloso",
        "roubodeveiculo": "qtd_roubo_veiculos",
        "furtodeveiculo": "qtd_furto_veiculos",
        "estupro": "qtd_estupro",
    }
    frame["_evento_sinesp"] = frame[event_column].map(
        lambda value: _canonical_security_event(value, event_map)
    )
    frame = frame[frame["_evento_sinesp"].isin(event_map)].copy()
    if frame.empty:
        raise ValueError(f"Nenhum indicador de segurança reconhecido em {path.name}.")

    name_code_cache: dict[tuple[str, str], str | None] = {}
    for municipality, uf in frame[[name_column, uf_column]].drop_duplicates().itertuples(index=False):
        key = (_text(uf).upper(), _text(municipality))
        name_code_cache[key] = _resolve_name_code(municipality, uf, censo_names)
    frame["cod_municipio_ibge"] = [
        name_code_cache[(_text(uf).upper(), _text(municipality))]
        for municipality, uf in zip(frame[name_column], frame[uf_column])
    ]
    frame = frame.dropna(subset=["cod_municipio_ibge"]).copy()
    if frame.empty:
        raise ValueError(f"Nenhum município do BancoVDE foi associado ao Censo em {path.name}.")

    for event_name, output_field in event_map.items():
        mask = frame["_evento_sinesp"].eq(event_name)
        source_column = victim_column if event_name in {"homicidiodoloso", "estupro"} else total_column
        frame.loc[mask, output_field] = frame.loc[mask, source_column].map(parse_count).fillna(0.0)

    metric_fields = list(event_map.values())
    for field in metric_fields:
        frame[field] = pd.to_numeric(frame[field], errors="coerce").fillna(0.0)

    result = frame.groupby("cod_municipio_ibge", as_index=False).agg(
        nome_municipio_sinesp=(name_column, "first"),
        sigla_uf_sinesp=(uf_column, "first"),
        **{field: (field, "sum") for field in metric_fields},
    )
    result["ano_referencia_sinesp"] = reference_year
    result["fonte_arquivo_sinesp"] = path.name
    result["fonte_dataset_sinesp"] = "MJSP - Dados Nacionais de Segurança Pública"
    return result.reset_index(drop=True)


def _find_column(columns: list[str], terms: tuple[str, ...]) -> str | None:
    candidates = [column for column in columns if all(term in normalize_label(column) for term in terms)]
    non_rate = [column for column in candidates if "taxa" not in normalize_label(column)]
    return (non_rate or candidates or [None])[0]


def normalize_security_file(
    path: Path,
    censo_lookup: dict[str, str],
    *,
    reference_year: int | None = 2022,
    censo_names: dict[tuple[str, str], str] | None = None,
) -> pd.DataFrame:
    """Converte a planilha municipal para uma linha por município/período."""

    raw = pd.read_excel(path, sheet_name=0, header=None, dtype=object)
    long_header_row = _find_long_header_row(raw)
    if long_header_row is not None:
        if censo_names is None:
            raise ValueError("O BancoVDE exige o mapa de nomes municipais do Censo.")
        return _normalize_long_security_file(
            path,
            raw,
            long_header_row,
            censo_names,
            reference_year=reference_year,
        )

    header_row = _find_header_row(raw)
    frame = pd.read_excel(path, sheet_name=0, header=header_row, dtype=object)
    frame.columns = [str(column).strip() for column in frame.columns]

    code_column = next(
        (column for column in frame.columns if "codigo" in normalize_label(column) and "municip" in normalize_label(column)),
        None,
    )
    if code_column is None:
        code_column = next((column for column in frame.columns if "ibge" in normalize_label(column)), None)
    name_column = next((column for column in frame.columns if "municip" in normalize_label(column) or normalize_label(column) == "cidade"), None)
    uf_column = next((column for column in frame.columns if normalize_label(column) in {"uf", "sigla uf", "estado"}), None)
    if code_column is None:
        raise ValueError(f"Código municipal não encontrado em {path.name}.")

    year_column = next((column for column in frame.columns if normalize_label(column) in {"ano", "ano referencia", "ano de referencia"}), None)
    if year_column is not None and reference_year is not None:
        years = pd.to_numeric(frame[year_column], errors="coerce")
        filtered = frame[years.eq(reference_year)].copy()
        if not filtered.empty:
            frame = filtered

    indicator_columns = {
        "qtd_homicidio_doloso": _find_column(list(frame.columns), ("homicid", "doloso")),
        "qtd_roubo_veiculos": _find_column(list(frame.columns), ("roubo", "veiculo")),
        "qtd_furto_veiculos": _find_column(list(frame.columns), ("furto", "veiculo")),
        "qtd_estupro": _find_column(list(frame.columns), ("estupro",)),
    }
    indicator_columns = {field: column for field, column in indicator_columns.items() if column is not None}
    if not indicator_columns:
        raise ValueError(f"Nenhum indicador de segurança reconhecido em {path.name}.")

    result = pd.DataFrame(
        {
            "cod_municipio_ibge": frame[code_column].map(lambda value: parse_municipality_code(value, censo_lookup)),
            "nome_municipio_sinesp": frame[name_column].map(_text) if name_column else "",
            "sigla_uf_sinesp": frame[uf_column].map(_text) if uf_column else "",
        }
    )
    for output_field, source_column in indicator_columns.items():
        result[output_field] = frame[source_column].map(parse_count)
    if year_column:
        result["ano_referencia_sinesp"] = pd.to_numeric(frame[year_column], errors="coerce").fillna(reference_year)
    else:
        result["ano_referencia_sinesp"] = reference_year

    result = result.dropna(subset=["cod_municipio_ibge"])
    if result["cod_municipio_ibge"].duplicated().any():
        raise ValueError("Há códigos municipais duplicados após o recorte do Sinesp; verifique o período antes de agregar.")
    result["fonte_arquivo_sinesp"] = path.name
    result["fonte_dataset_sinesp"] = "MJSP - Dados Nacionais de Segurança Pública"
    return result.reset_index(drop=True)

