"""Baixa e extrai o IDEB municipal 2025 dos arquivos oficiais do Inep."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys
import urllib.request
import zipfile

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from brasilcamadas.ideb import (  # noqa: E402
    IDEB_REFERENCE_YEAR,
    IDEB_DOWNLOAD_URLS,
    IDEB_SOURCE_URL,
    build_ideb_municipality_table,
)


def _extract_xlsx_if_needed(input_dir: Path, stage: str) -> Path:
    file_stage = stage.removeprefix("anos_")
    pattern = f"*anos_{file_stage}_municipios_{IDEB_REFERENCE_YEAR}.xlsx"
    candidates = sorted(input_dir.rglob(pattern))
    if candidates:
        return candidates[0]

    zips = sorted(input_dir.glob(f"*anos_{file_stage}_municipios_{IDEB_REFERENCE_YEAR}.zip"))
    if not zips:
        download_path = input_dir / f"divulgacao_anos_{file_stage}_municipios_{IDEB_REFERENCE_YEAR}.zip"
        download_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"[INFO] Baixando IDEB {IDEB_REFERENCE_YEAR} ({stage}): {IDEB_DOWNLOAD_URLS[stage]}")
        request = urllib.request.Request(IDEB_DOWNLOAD_URLS[stage], headers={"User-Agent": "brasil-em-camadas/0.3"})
        with urllib.request.urlopen(request, timeout=300) as response, download_path.open("wb") as output:
            while block := response.read(1024 * 1024):
                output.write(block)
        zips = [download_path]

    extract_dir = input_dir / f"extraido_anos_{file_stage}_{IDEB_REFERENCE_YEAR}"
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zips[0]) as archive:
        archive.extractall(extract_dir)
    candidates = sorted(extract_dir.rglob("*.xlsx"))
    if not candidates:
        raise FileNotFoundError(f"Nenhum XLSX encontrado dentro de {zips[0].name}")
    return candidates[0]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "educacao" / "ideb",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "data" / "curated" / "educacao" / "ideb_2025_municipio.csv",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    files = {
        stage: _extract_xlsx_if_needed(args.input_dir, stage)
        for stage in ("anos_iniciais", "anos_finais")
    }
    result = build_ideb_municipality_table(files)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, encoding="utf-8")
    metadata = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "fonte": IDEB_SOURCE_URL,
        "ano_referencia": IDEB_REFERENCE_YEAR,
        "arquivos": {stage: str(path) for stage, path in files.items()},
        "municipios": int(len(result)),
        "municipios_com_anos_iniciais": int(result["ideb_anos_iniciais"].notna().sum()),
        "municipios_com_anos_finais": int(result["ideb_anos_finais"].notna().sum()),
    }
    args.output.with_suffix(".metadata.json").write_text(
        __import__("json").dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Municípios no IDEB: {len(result)}")
    print(f"[OK] Anos iniciais com nota: {metadata['municipios_com_anos_iniciais']}")
    print(f"[OK] Anos finais com nota: {metadata['municipios_com_anos_finais']}")
    print(f"[OK] Saída: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
