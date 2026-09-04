"""Ingestão do arquivo municipal básico do Censo Demográfico 2022."""

from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
import zipfile
from pathlib import Path
from typing import Any


CENSO_BASIC_URL = (
    "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/"
    "Agregados_por_Setores_Censitarios/Agregados_por_Municipio_csv/"
    "Agregados_por_municipios_basico_BR_20260520.zip"
)

CENSO_BASIC_ZIP_NAME = "Agregados_por_municipios_basico_BR_20260520.zip"
CENSO_BASIC_CSV_NAME = "Agregados_por_municipios_basico_BR.csv"

UF_CODE_TO_SIGLA = {
    "11": "RO",
    "12": "AC",
    "13": "AM",
    "14": "RR",
    "15": "PA",
    "16": "AP",
    "17": "TO",
    "21": "MA",
    "22": "PI",
    "23": "CE",
    "24": "RN",
    "25": "PB",
    "26": "PE",
    "27": "AL",
    "28": "SE",
    "29": "BA",
    "31": "MG",
    "32": "ES",
    "33": "RJ",
    "35": "SP",
    "41": "PR",
    "42": "SC",
    "43": "RS",
    "50": "MS",
    "51": "MT",
    "52": "GO",
    "53": "DF",
}

REQUIRED_COLUMNS = {
    "CD_MUN",
    "NM_MUN",
    "CD_REGIAO",
    "NM_REGIAO",
    "CD_UF",
    "NM_UF",
    "AREA_KM2",
    "v0001",
    "v0002",
    "v0003",
    "v0004",
    "v0005",
    "v0006",
    "v0007",
}


def sha256_file(path: Path) -> str:
    """Calcula o hash do arquivo para registrar a versão local da fonte."""

    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download_file(url: str, destination: Path) -> dict[str, Any]:
    """Baixa uma fonte pública e retorna metadados básicos da extração."""

    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "brasil-em-camadas/0.1 (portfolio-data-project)"},
    )
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as output:
        while block := response.read(1024 * 1024):
            output.write(block)

    return {
        "url": url,
        "arquivo": destination.name,
        "bytes": destination.stat().st_size,
        "sha256": sha256_file(destination),
    }


def extract_zip(zip_path: Path, destination: Path) -> Path:
    """Extrai o ZIP e retorna o CSV municipal encontrado."""

    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(destination)

    csv_path = destination / CENSO_BASIC_CSV_NAME
    if not csv_path.exists():
        candidates = list(destination.rglob("*.csv"))
        if len(candidates) != 1:
            raise FileNotFoundError(
                f"Não foi possível identificar o CSV do Censo em {destination}."
            )
        csv_path = candidates[0]
    return csv_path


def parse_number(value: str, *, integer: bool = False) -> int | float | None:
    """Converte números do CSV do IBGE, que usa vírgula decimal."""

    normalized = value.strip()
    if normalized in {"", ".", "-"}:
        return None

    if integer and "," not in normalized and "." in normalized:
        # Campos inteiros do IBGE podem chegar com ponto de milhar.
        normalized = normalized.replace(".", "")
    elif "," in normalized:
        normalized = normalized.replace(".", "").replace(",", ".")

    number = float(normalized)
    if integer:
        return int(round(number))
    return number


def normalize_censo_basic(input_csv: Path, output_csv: Path) -> dict[str, Any]:
    """Produz a tabela municipal padronizada do arquivo básico do Censo."""

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    seen_codes: set[str] = set()

    with input_csv.open("r", encoding="latin-1", newline="") as source:
        reader = csv.DictReader(source, delimiter=";")
        columns = set(reader.fieldnames or [])
        missing_columns = REQUIRED_COLUMNS - columns
        if missing_columns:
            raise ValueError(
                "Colunas obrigatórias ausentes no Censo: "
                + ", ".join(sorted(missing_columns))
            )

        for row_number, row in enumerate(reader, start=2):
            municipality_code = row["CD_MUN"].strip().zfill(7)
            if municipality_code in seen_codes:
                raise ValueError(
                    f"Código municipal duplicado na linha {row_number}: {municipality_code}"
                )
            seen_codes.add(municipality_code)

            uf_code = row["CD_UF"].strip().zfill(2)
            uf_acronym = UF_CODE_TO_SIGLA.get(uf_code)
            if uf_acronym is None:
                raise ValueError(f"Código de UF não reconhecido na linha {row_number}: {uf_code}")

            records.append(
                {
                    "cod_municipio_ibge": municipality_code,
                    "nome_municipio": row["NM_MUN"].strip(),
                    "cod_uf_ibge": uf_code,
                    "sigla_uf": uf_acronym,
                    "nome_uf": row["NM_UF"].strip(),
                    "regiao": row["NM_REGIAO"].strip(),
                    "area_km2": parse_number(row["AREA_KM2"]),
                    "populacao_total": parse_number(row["v0001"], integer=True),
                    "total_domicilios": parse_number(row["v0002"], integer=True),
                    "total_domicilios_particulares": parse_number(row["v0003"], integer=True),
                    "total_domicilios_coletivos": parse_number(row["v0004"], integer=True),
                    "media_moradores_domicilio_particular_ocupado": parse_number(row["v0005"]),
                    "pct_domicilios_imputados": parse_number(row["v0006"]),
                    "total_domicilios_particulares_ocupados": parse_number(
                        row["v0007"], integer=True
                    ),
                    "ano_referencia": 2022,
                    "fonte_dataset": "IBGE Censo Demográfico 2022 - agregados por município",
                }
            )

    output_fields = list(records[0].keys()) if records else []
    with output_csv.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(records)

    return {
        "input": str(input_csv),
        "output": str(output_csv),
        "rows": len(records),
        "columns": output_fields,
        "input_sha256": sha256_file(input_csv),
    }


def write_metadata(metadata_path: Path, metadata: dict[str, Any]) -> None:
    """Salva metadados legíveis e versionáveis sobre a execução."""

    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
