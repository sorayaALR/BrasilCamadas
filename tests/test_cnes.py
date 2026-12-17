import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from brasilcamadas.cnes import (
    build_cnes_municipality_summary,
    is_basic_unit,
    parse_cnes_municipality_code,
)


class CnesTests(unittest.TestCase):
    def test_normalizes_six_digit_municipality_code(self):
        self.assertEqual(parse_cnes_municipality_code("110001"), "110001")
        self.assertEqual(parse_cnes_municipality_code(110001.0), "110001")
        self.assertIsNone(parse_cnes_municipality_code("1100015"))

    def test_identifies_basic_unit_types(self):
        self.assertTrue(is_basic_unit("02"))
        self.assertTrue(is_basic_unit("1"))
        self.assertFalse(is_basic_unit("05"))

    def test_aggregates_by_seven_digit_ibge_code(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "cnes.json"
            path.write_text(
                json.dumps(
                    [
                        {"CO_IBGE": "110001", "CO_UF": "11", "NO_FANTASIA": "UBS A", "TP_UNIDADE": "02"},
                        {"CO_IBGE": "110001", "CO_UF": "11", "NO_FANTASIA": "Hospital B", "TP_UNIDADE": "05"},
                        {"CO_IBGE": "999999", "CO_UF": "99", "NO_FANTASIA": "Fora", "TP_UNIDADE": "02"},
                    ]
                ),
                encoding="utf-8",
            )
            rows, stats = build_cnes_municipality_summary(path, {"110001": "1100015"})

            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["cod_municipio_ibge"], "1100015")
            self.assertEqual(rows[0]["qtd_estabelecimentos_saude"], 2)
            self.assertEqual(rows[0]["qtd_unidades_basicas"], 1)
            self.assertEqual(stats["registros_sem_match_censo"], 1)


if __name__ == "__main__":
    unittest.main()
