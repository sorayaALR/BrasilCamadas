"""Leitura e consolidação dos indicadores municipais do SNIS-AE 2022."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import unicodedata

import pandas as pd


SNIS_AE_URL = (
    "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/"
    "saneamento/snis/produtos-do-snis/diagnosticos/"
    "diagnostico_tematico_visao_geral_ae_snis_2023_atualizado2.zip"
)

SNIS_REFERENCE_YEAR = 2022
SNIS_PUBLICATION_YEAR = 2023

SELECTED_INDICATORS = {
    "IN055": "pct_atendimento_total_agua",
    "IN023": "pct_atendimento_urbano_agua",
    "IN056": "pct_atendimento_total_esgoto_ref_agua",
    "IN024": "pct_atendimento_urbano_esgoto_ref_agua",
    "IN047": "pct_atendimento_urbano_esgoto_ref_esgoto",
    "IN015": "pct_coleta_esgoto",
    "IN016": "pct_tratamento_esgoto",
    "IN046": "pct_esgoto_tratado_ref_agua_consumida",
    "IN049": "pct_perdas_distribuicao",
}

INDICATOR_DESCRIPTIONS = {
    "IN055": "Índice de atendimento total de água",
    "IN023": "Índice de atendimento urbano de água",
    "IN056": "Índice de atendimento total de esgoto referido aos municípios atendidos com água",
    "IN024": "Índice de atendimento urbano de esgoto referido aos municípios atendidos com água",
    "IN047": "Índice de atendimento urbano de esgoto referido aos municípios atendidos com esgoto",
    "IN015": "Índice de coleta de esgoto",
    "IN016": "Índice de tratamento de esgoto",
    "IN046": "Índice de esgoto tratado referido à água consumida",
    "IN049": "Índice de perdas na distribuição",
}


def _text(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def _ascii_lower(value: Any) -> str:
    normalized = unicodedata.normalize("NFKD", _text(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()


def parse_snis_code(value: Any, length: int) -> str | None:
    """Converte códigos lidos como número ou texto para uma string estável."""

    text = _text(value)
    if not text or text.lower() in {"nan", "none", "-"}:
        return None
    if text.endswith(".0") and text[:-2].isdigit():
        text = text[:-2]
    if not text.isdigit() or len(text) > length:
        return None
    return text.zfill(length)


def normalize_service_type(value: Any) -> str | None:
    """Padroniza as variações de Água, Esgoto e Água e Esgotos."""

    value_lower = _ascii_lower(value)
    has_water = "agua" in value_lower
    has_sewage = "esgoto" in value_lower
    if has_water and has_sewage:
        return "agua_esgoto"
    if has_water:
        return "agua"
    if has_sewage:
        return "esgoto"
    return None


def parse_metric(value: Any) -> float | None:
    if pd.isna(value):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = _text(value)
    if not text or text.lower() in {"nan", "none", "-"}:
        return None
    try:
        if "," in text:
            text = text.replace(".", "").replace(",", ".")
        return float(text)
    except ValueError as error:
        raise ValueError(f"Valor numérico SNIS inválido: {value!r}") from error


def _find_header_rows(frame: pd.DataFrame) -> tuple[int, int]:
    header_row = None
    for index in range(min(20, len(frame))):
        first_cell = _ascii_lower(frame.iloc[index, 0])
        if "codigo do municipio" in first_cell:
            header_row = index
            break
    if header_row is None:
        raise ValueError("Cabeçalho municipal não encontrado no arquivo do SNIS.")
    code_row = header_row + 2
    if code_row >= len(frame):
        raise ValueError("Linha de códigos dos indicadores ausente no arquivo do SNIS.")
    return header_row, code_row


def _is_municipal_data(value: Any) -> bool:
    code = parse_snis_code(value, 6)
    return code is not None and len(code) == 6


def read_indicator_file(path: Path, censo_lookup: dict[str, str]) -> list[dict[str, Any]]:
    """Extrai os indicadores selecionados de um arquivo de indicadores do SNIS."""

    frame = pd.read_excel(path, sheet_name=0, engine="xlrd", header=None, dtype=object)
    header_row, code_row = _find_header_rows(frame)
    indicator_codes = [_text(value).upper() for value in frame.iloc[code_row].tolist()]

    positions: dict[str, int] = {}
    for code in SELECTED_INDICATORS:
        if code not in indicator_codes:
            raise ValueError(f"Indicador {code} ausente em {path.name}.")
        positions[code] = indicator_codes.index(code)

    records: list[dict[str, Any]] = []
    for _, row in frame.iloc[code_row + 1 :].iterrows():
        if not _is_municipal_data(row.iloc[0]):
            continue

        municipality_snis = parse_snis_code(row.iloc[0], 6)
        assert municipality_snis is not None
        municipality_ibge = censo_lookup.get(municipality_snis)
        service_original = _text(row.iloc[9])
        service_type = normalize_service_type(service_original)
        if service_type is None:
            # Existem registros sem tipo de serviço e sem indicadores. Eles não
            # podem alimentar a camada analítica.
            continue

        record: dict[str, Any] = {
            "cod_municipio_snis": municipality_snis,
            "cod_municipio_ibge": municipality_ibge,
            "nome_municipio_snis": _text(row.iloc[1]),
            "sigla_uf_snis": _text(row.iloc[2]),
            "cod_prestador_snis": parse_snis_code(row.iloc[4], 8),
            "nome_prestador": _text(row.iloc[5]),
            "sigla_prestador": _text(row.iloc[6]),
            "abrangencia": _text(row.iloc[7]),
            "natureza_juridica": _text(row.iloc[8]),
            "tipo_servico_original": service_original,
            "tipo_servico": service_type,
            "ano_referencia": SNIS_REFERENCE_YEAR,
            "ano_publicacao": SNIS_PUBLICATION_YEAR,
            "fonte_arquivo": path.name,
        }
        for code, field_name in SELECTED_INDICATORS.items():
            record[field_name] = parse_metric(row.iloc[positions[code]])
        record["flag_valores_fora_faixa"] = any(
            value is not None and not 0 <= value <= 100
            for field_name in SELECTED_INDICATORS.values()
            for value in [record[field_name]]
        )
        records.append(record)

    return records


def resolve_unique(values: pd.Series) -> float | None:
    """Retorna um valor quando ele é unívoco; caso contrário, retorna ausente."""

    valid = sorted({float(value) for value in values.dropna()})
    if len(valid) == 1:
        return valid[0]
    return None


def build_municipality_summary(provider_frame: pd.DataFrame) -> pd.DataFrame:
    """Resume o SNIS por município sem fazer médias inválidas de percentuais."""

    metric_fields = list(SELECTED_INDICATORS.values())
    group_fields = ["cod_municipio_ibge"]
    summary_rows: list[dict[str, Any]] = []

    for municipality_code, group in provider_frame.groupby(group_fields, dropna=False):
        if isinstance(municipality_code, tuple):
            municipality_code = municipality_code[0]
        row: dict[str, Any] = {
            "cod_municipio_ibge": municipality_code if municipality_code else None,
            "ano_referencia": SNIS_REFERENCE_YEAR,
            "qtd_registros_snis": int(len(group)),
            "qtd_prestadores_snis": int(group["cod_prestador_snis"].nunique(dropna=True)),
            "tipos_servico_snis": " | ".join(sorted(group["tipo_servico"].dropna().unique())),
            "flag_multiplos_prestadores": bool(group["cod_prestador_snis"].nunique(dropna=True) > 1),
            "flag_valores_ambiguos": False,
            "flag_valores_fora_faixa": bool(
                group.get(
                    "flag_valores_fora_faixa",
                    pd.Series(False, index=group.index),
                )
                .fillna(False)
                .any()
            ),
        }
        for field in metric_fields:
            values = group[field]
            unique_values = {float(value) for value in values.dropna()}
            row[field] = resolve_unique(values)
            if len(unique_values) > 1:
                row["flag_valores_ambiguos"] = True
        available = sum(row[field] is not None for field in metric_fields)
        row["pct_cobertura_indicadores_snis"] = available / len(metric_fields) * 100
        row["flag_snis_sem_dado"] = available == 0
        summary_rows.append(row)

    return pd.DataFrame(summary_rows)


def build_censo_snis_mart(censo_csv: Path, summary_frame: pd.DataFrame) -> pd.DataFrame:
    """Faz o left join seguro entre Censo e resumo municipal do SNIS."""

    censo = pd.read_csv(censo_csv, dtype={"cod_municipio_ibge": "string"})
    if summary_frame["cod_municipio_ibge"].duplicated().any():
        raise ValueError("Resumo do SNIS possui códigos municipais duplicados.")
    mart = censo.merge(
        summary_frame,
        on="cod_municipio_ibge",
        how="left",
        validate="one_to_one",
        indicator="_merge_snis",
    )
    mart["flag_snis_sem_dado"] = mart["flag_snis_sem_dado"].fillna(True).astype(bool)
    mart["qtd_registros_snis"] = mart["qtd_registros_snis"].fillna(0).astype(int)
    mart["qtd_prestadores_snis"] = mart["qtd_prestadores_snis"].fillna(0).astype(int)
    mart["flag_multiplos_prestadores"] = mart["flag_multiplos_prestadores"].fillna(False).astype(bool)
    mart["flag_valores_ambiguos"] = mart["flag_valores_ambiguos"].fillna(False).astype(bool)
    mart["flag_valores_fora_faixa"] = mart["flag_valores_fora_faixa"].fillna(False).astype(bool)
    mart["_merge_snis"] = mart["_merge_snis"].map({"both": "encontrado", "left_only": "sem_registro"})
    return mart


def write_metadata(path: Path, metadata: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
