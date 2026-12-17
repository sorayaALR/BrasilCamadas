import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from brasilcamadas.ideb import (
    build_ideb_municipality_table,
    is_public_network,
    normalize_ideb_file,
    parse_ibge_code,
    parse_ideb,
)


class IdebParsingTests(unittest.TestCase):
    def test_normalizes_ibge_code_from_xlsx_number(self):
        self.assertEqual(parse_ibge_code(1100015.0), "1100015")
        self.assertEqual(parse_ibge_code("1100015"), "1100015")

    def test_parses_missing_score_as_missing(self):
        self.assertIsNone(parse_ideb("-"))
        self.assertAlmostEqual(parse_ideb("5,3"), 5.3)

    def test_detects_public_network_with_source_encoding(self):
        self.assertTrue(is_public_network("Pública"))
        self.assertTrue(is_public_network("P�blica"))
        self.assertFalse(is_public_network("Municipal"))

    def test_keeps_only_public_network_and_does_not_average(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "ideb.xlsx"
            frame = pd.DataFrame(
                [
                    ["RO", 1100015, "A", "Estadual", 5.9],
                    ["RO", 1100015, "A", "Pública", 5.3],
                    ["RO", 1100023, "B", "Pública", "-"],
                ],
                columns=["SG_UF", "CO_MUNICIPIO", "NO_MUNICIPIO", "REDE", "VL_OBSERVADO_2023"],
            )
            frame.to_excel(path, index=False, startrow=9)
            result = normalize_ideb_file(path, "anos_iniciais")

            self.assertEqual(len(result), 2)
            self.assertAlmostEqual(result.loc[result["cod_municipio_ibge"] == "1100015", "ideb_anos_iniciais"].iloc[0], 5.3)
            self.assertTrue(result.loc[result["cod_municipio_ibge"] == "1100023", "flag_ideb_sem_dado"].iloc[0])

    def test_combines_stages_by_ibge_code(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for stage, value in [("iniciais", 5.3), ("finais", 4.7)]:
                path = root / f"{stage}.xlsx"
                frame = pd.DataFrame(
                    [["RO", 1100015, "A", "Pública", value]],
                    columns=["SG_UF", "CO_MUNICIPIO", "NO_MUNICIPIO", "REDE", "VL_OBSERVADO_2023"],
                )
                frame.to_excel(path, index=False, startrow=9)
            result = build_ideb_municipality_table(
                {"anos_iniciais": root / "iniciais.xlsx", "anos_finais": root / "finais.xlsx"}
            )
            self.assertEqual(len(result), 1)
            self.assertEqual(result.loc[0, "qtd_etapas_ideb"], 2)
            self.assertAlmostEqual(result.loc[0, "ideb_anos_finais"], 4.7)


if __name__ == "__main__":
    unittest.main()
