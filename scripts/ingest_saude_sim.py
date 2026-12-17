"""Baixa e agrega mortalidade municipal do SIM/MS."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.request
import zipfile

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from brasilcamadas.sim import (  # noqa: E402
    SIM_DOWNLOAD_URL,
    SIM_REFERENCE_YEAR,
    SIM_SOURCE_URL,
    aggregate_sim_municipal,
)


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "brasil-em-camadas/0.2"})
    with urllib.request.urlopen(request, timeout=600) as response, destination.open("wb") as output:
        while block := response.read(1024 * 1024):
            output.write(block)


def extract_csv(zip_path: Path, staging_dir: Path) -> Path:
    staging_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(staging_dir)
    csv_files = sorted(staging_dir.glob("Mortalidade_Geral_*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"Nenhum CSV de mortalidade encontrado dentro de {zip_path.name}.")
    return csv_files[0]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--zip-path",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "saude" / "sim" / "Mortalidade_Geral_2023_csv.zip",
    )
    parser.add_argument(
        "--input-csv",
        type=Path,
        help="CSV já extraído; se omitido, o ZIP oficial é baixado/extraído automaticamente.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "saude" / "sim_municipio_2023.csv",
    )
    parser.add_argument(
        "--censo-csv",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "ibge" / "censo_2022_municipio.csv",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    input_csv = args.input_csv
    if input_csv is None:
        if not args.zip_path.exists():
            print(f"[INFO] Baixando SIM: {SIM_DOWNLOAD_URL}")
            download(SIM_DOWNLOAD_URL, args.zip_path)
        input_csv = extract_csv(args.zip_path, PROJECT_ROOT / "data" / "staging" / "saude" / "sim")

    censo = pd.read_csv(args.censo_csv, dtype={"cod_municipio_ibge": "string"})
    censo_lookup = {code[:6]: code for code in censo["cod_municipio_ibge"].dropna().astype(str)}
    result, stats = aggregate_sim_municipal(input_csv, censo_lookup)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, encoding="utf-8")
    metadata = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "fonte": SIM_SOURCE_URL,
        "arquivo_download": SIM_DOWNLOAD_URL,
        "ano_referencia": SIM_REFERENCE_YEAR,
        "arquivo_csv": str(input_csv),
        **stats,
    }
    args.output.with_suffix(".metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[OK] Registros SIM lidos: {stats['registros_lidos']}")
    print(f"[OK] Municípios agregados: {stats['municipios_agregados']}")
    print(f"[OK] Saída: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
