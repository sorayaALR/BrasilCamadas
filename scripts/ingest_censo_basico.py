"""Baixa e normaliza a primeira base do projeto Brasil em Camadas."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from brasilcamadas.censo2022 import (  # noqa: E402
    CENSO_BASIC_URL,
    CENSO_BASIC_ZIP_NAME,
    extract_zip,
    download_file,
    normalize_censo_basic,
    sha256_file,
    write_metadata,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-csv",
        type=Path,
        help="CSV já extraído; quando omitido, o ZIP oficial é baixado ou reutilizado.",
    )
    parser.add_argument("--url", default=CENSO_BASIC_URL, help="URL do ZIP oficial do IBGE.")
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "ibge" / "censo_2022",
    )
    parser.add_argument(
        "--staging-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "staging" / "ibge" / "censo_2022_basico",
    )
    parser.add_argument(
        "--output-csv",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "ibge" / "censo_2022_municipio.csv",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    metadata: dict[str, object] = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "fonte": args.url,
    }

    if args.input_csv:
        input_csv = args.input_csv
        metadata["modo"] = "csv_existente"
    else:
        metadata["modo"] = "download_e_extracao"
        zip_path = args.raw_dir / CENSO_BASIC_ZIP_NAME
        if zip_path.exists():
            metadata["download"] = {
                "url": args.url,
                "arquivo": zip_path.name,
                "bytes": zip_path.stat().st_size,
                "sha256": sha256_file(zip_path),
                "reutilizado": True,
            }
        else:
            metadata["download"] = download_file(args.url, zip_path)
        input_csv = extract_zip(zip_path, args.staging_dir)

    result = normalize_censo_basic(input_csv, args.output_csv)
    metadata["normalizacao"] = result
    metadata_path = args.output_csv.with_suffix(".metadata.json")
    write_metadata(metadata_path, metadata)

    print(f"[OK] Linhas produzidas: {result['rows']}")
    print(f"[OK] Saída: {args.output_csv}")
    print(f"[OK] Metadados: {metadata_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
