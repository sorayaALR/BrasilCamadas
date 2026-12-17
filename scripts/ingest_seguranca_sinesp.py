"""Converte os indicadores municipais do Sinesp para a camada curada."""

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

from brasilcamadas.sinesp import (  # noqa: E402
    SINESP_MUNICIPAL_DOWNLOAD_URL,
    SINESP_SOURCE_URL,
    build_municipality_name_lookup,
    normalize_security_file,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-xlsx",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "seguranca" / "sinesp" / "BancoVDE_2022.xlsx",
    )
    parser.add_argument(
        "--censo-csv",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "ibge" / "censo_2022_municipio.csv",
    )
    parser.add_argument("--ano", type=int, default=2022)
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "seguranca" / "sinesp_municipio.csv",
    )
    return parser


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "brasil-em-camadas/0.1"})
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as output:
        while block := response.read(1024 * 1024):
            output.write(block)


def main() -> int:
    args = build_parser().parse_args()
    if not args.input_xlsx.exists():
        print(f"[INFO] Baixando Sinesp: {SINESP_MUNICIPAL_DOWNLOAD_URL}")
        download(SINESP_MUNICIPAL_DOWNLOAD_URL, args.input_xlsx)
    censo = pd.read_csv(args.censo_csv, dtype={"cod_municipio_ibge": "string"})
    censo_lookup = {code[:6]: code for code in censo["cod_municipio_ibge"].dropna().astype(str)}
    censo_names = build_municipality_name_lookup(censo)
    result = normalize_security_file(
        args.input_xlsx,
        censo_lookup,
        reference_year=args.ano,
        censo_names=censo_names,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, encoding="utf-8")
    metadata = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "fonte": SINESP_SOURCE_URL,
        "download": SINESP_MUNICIPAL_DOWNLOAD_URL,
        "arquivo_download": str(args.input_xlsx),
        "ano_referencia": args.ano,
        "municipios": int(len(result)),
        "colunas": result.columns.tolist(),
    }
    args.output.with_suffix(".metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[OK] Municípios no Sinesp: {len(result)}")
    print(f"[OK] Saída: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

