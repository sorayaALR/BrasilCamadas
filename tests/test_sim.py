import tempfile
import unittest
from pathlib import Path

import pandas as pd

from brasilcamadas.sim import (
    aggregate_sim_municipal,
    is_aggression,
    is_external_cause,
    is_traffic_accident,
)
class SimTests(unittest.TestCase):
    def test_classifies_external_causes(self):
        self.assertTrue(is_external_cause("*X85"))
        self.assertTrue(is_external_cause("V89"))
        self.assertFalse(is_external_cause("I10"))

    def test_classifies_aggression_and_traffic(self):
        self.assertTrue(is_aggression("X95"))
        self.assertTrue(is_aggression("Y04"))
        self.assertTrue(is_traffic_accident("V89"))
        self.assertFalse(is_traffic_accident("X95"))

    def test_aggregates_non_fetal_records_by_residence(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sim.csv"
            frame = pd.DataFrame(
                [
                    ["2", "110001", "X85"],
                    ["2", "110001", "V89"],
                    ["1", "110001", "X85"],
                    ["2", "110002", "I10"],
                ],
                columns=["TIPOBITO", "CODMUNRES", "CAUSABAS"],
            )
            frame.to_csv(path, sep=";", index=False, encoding="latin1")
            result, stats = aggregate_sim_municipal(path, {"110001": "1100015", "110002": "1100023"}, chunksize=2)
            first = result.set_index("cod_municipio_ibge").loc["1100015"]
            self.assertEqual(int(first["qtd_obitos_total"]), 2)
            self.assertEqual(int(first["qtd_obitos_agressoes"]), 1)
            self.assertEqual(int(first["qtd_obitos_transito"]), 1)
            self.assertEqual(stats["registros_nao_fetais"], 3)

    def test_accepts_official_lowercase_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sim.csv"
            frame = pd.DataFrame(
                [["2", "110001", "X85"]],
                columns=["tipobito", "codmunres", "causabas"],
            )
            frame.to_csv(path, sep=";", index=False, encoding="latin1")
            result, _ = aggregate_sim_municipal(
                path,
                {"110001": "1100015"},
            )
            self.assertEqual(
                int(result.set_index("cod_municipio_ibge").loc["1100015", "qtd_obitos_agressoes"]),
                1,
            )
