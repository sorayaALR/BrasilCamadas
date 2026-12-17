import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from brasilcamadas.sinesp import (
    build_municipality_name_lookup,
    normalize_security_file,
    parse_count,
    parse_municipality_code,
)


class SinespTests(unittest.TestCase):
    def test_normalizes_codes_with_censo_lookup(self):
        self.assertEqual(parse_municipality_code("110001", {"110001": "1100015"}), "1100015")
        self.assertEqual(parse_municipality_code("1100015"), "1100015")
        self.assertIsNone(parse_municipality_code("abc"))

    def test_parses_counts_and_missing_values(self):
        self.assertEqual(parse_count("12"), 12.0)
        self.assertEqual(parse_count("1.234"), 1.234)
        self.assertIsNone(parse_count("-"))

    def test_normalizes_municipal_file_and_filters_year(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "sinesp.xlsx"
            frame = pd.DataFrame(
                [
                    [2021, "RO", 110001, "A", 10, 20, 30, 2],
                    [2022, "RO", 110001, "A", 11, 21, 31, 3],
                ],
                columns=["Ano", "UF", "Código do Município", "Município", "Homicídio Doloso", "Roubo de Veículo", "Furto de Veículo", "Estupro"],
            )
            frame.to_excel(path, index=False, startrow=2)
            result = normalize_security_file(path, {"110001": "1100015"}, reference_year=2022)

            self.assertEqual(len(result), 1)
            self.assertEqual(result.loc[0, "cod_municipio_ibge"], "1100015")
            self.assertEqual(result.loc[0, "qtd_homicidio_doloso"], 11.0)
            self.assertEqual(result.loc[0, "ano_referencia_sinesp"], 2022)

    def test_normalizes_current_long_bancovde_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "BancoVDE_2022.xlsx"
            frame = pd.DataFrame(
                [
                    ["RO", "Alta Floresta D'Oeste", "Homicídio doloso", "2022-01-01", 2, None],
                    ["RO", "Alta Floresta D'Oeste", "Roubo de veículo", "2022-02-01", None, 3],
                ],
                columns=["uf", "municipio", "evento", "data_referencia", "total_vitima", "total"],
            )
            frame.to_excel(path, index=False)
            censo = pd.DataFrame(
                [["1100015", "Alta Floresta D'Oeste", "RO"]],
                columns=["cod_municipio_ibge", "nome_municipio", "sigla_uf"],
            )
            result = normalize_security_file(
                path,
                {"110001": "1100015"},
                reference_year=2022,
                censo_names=build_municipality_name_lookup(censo),
            )

            self.assertEqual(len(result), 1)
            self.assertEqual(result.loc[0, "cod_municipio_ibge"], "1100015")
            self.assertEqual(result.loc[0, "qtd_homicidio_doloso"], 2.0)
            self.assertEqual(result.loc[0, "qtd_roubo_veiculos"], 3.0)


if __name__ == "__main__":
    unittest.main()
