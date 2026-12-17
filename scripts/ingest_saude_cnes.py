"""Baixa e agrega a relação de estabelecimentos do CNES por município."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.request

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from brasilcamadas.cnes import (  # noqa: E402
    CNES_PERIOD,
    CNES_SOURCE_URL,
    CNES_URL,
    build_cnes_municipality_summary,
    extract_cnes_zip,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path)
    parser.add_argument(
        "--zip-path",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "saude" / "cnes" / "cnes_estabelecimentos_json.zip",
    )
    parser.add_argument(
        "--censo-csv",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "ibge" / "censo_2022_municipio.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "saude" / "cnes_municipio.csv",
    )
    return parser


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "brasil-em-camadas/0.1"})
    with urllib.request.urlopen(request, timeout=180) as response, destination.open("wb") as output:
        while block := response.read(1024 * 1024):
            output.write(block)


def main() -> int:
    args = build_parser().parse_args()
    input_json = args.input_json
    if input_json is None:
        if not args.zip_path.exists():
            print(f"[INFO] Baixando CNES: {CNES_URL}")
            download(CNES_URL, args.zip_path)
        input_json = extract_cnes_zip(args.zip_path, PROJECT_ROOT / "data" / "staging" / "saude" / "cnes")
    if not input_json.exists():
        raise FileNotFoundError(f"JSON CNES não encontrado: {input_json}")

    censo = pd.read_csv(args.censo_csv, dtype={"cod_municipio_ibge": "string"})
    censo_lookup = {code[:6]: code for code in censo["cod_municipio_ibge"].dropna().astype(str)}
    rows, stats = build_cnes_municipality_summary(input_json, censo_lookup)
    output = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output, index=False, encoding="utf-8")
    metadata = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "fonte": CNES_SOURCE_URL,
        "arquivo_download": CNES_URL,
        "periodo_referencia": CNES_PERIOD,
        "arquivo_json": str(input_json),
        "municipios": int(len(output)),
        **stats,
    }
    args.output.with_suffix(".metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[OK] Registros CNES lidos: {stats['registros_lidos']}")
    print(f"[OK] Municípios agregados: {len(output)}")
    print(f"[OK] Saída: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

