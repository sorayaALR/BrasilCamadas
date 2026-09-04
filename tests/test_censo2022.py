import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from brasilcamadas.censo2022 import normalize_censo_basic, parse_number


class ParseNumberTests(unittest.TestCase):
    def test_parses_integer(self):
        self.assertEqual(parse_number("21.494", integer=True), 21494)

    def test_parses_decimal_with_comma(self):
        self.assertAlmostEqual(parse_number("7067,1267819"), 7067.1267819)

    def test_empty_values_are_missing(self):
        self.assertIsNone(parse_number("."))
        self.assertIsNone(parse_number(""))


class NormalizeCensoTests(unittest.TestCase):
    def test_normalizes_minimal_municipal_file(self):
        header = (
            "CD_MUN;NM_MUN;CD_REGIAO;NM_REGIAO;CD_UF;NM_UF;AREA_KM2;"
            "v0001;v0002;v0003;v0004;v0005;v0006;v0007\n"
        )
        row = "1100015;Alta Floresta D'Oeste;1;Norte;11;Rondônia;7067,1;21494;10081;10062;19;2,8;0,0295;7699\n"

        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.csv"
            output = temp / "output.csv"
            source.write_text(header + row, encoding="latin-1")

            result = normalize_censo_basic(source, output)

            self.assertEqual(result["rows"], 1)
            with output.open(encoding="utf-8", newline="") as file:
                record = next(csv.DictReader(file))
            self.assertEqual(record["cod_municipio_ibge"], "1100015")
            self.assertEqual(record["sigla_uf"], "RO")
            self.assertEqual(record["populacao_total"], "21494")
            self.assertEqual(record["ano_referencia"], "2022")


if __name__ == "__main__":
    unittest.main()
