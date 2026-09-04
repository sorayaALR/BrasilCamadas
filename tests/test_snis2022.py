import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from brasilcamadas.snis2022 import (
    SELECTED_INDICATORS,
    _is_municipal_data,
    build_municipality_summary,
    normalize_service_type,
    parse_snis_code,
)


class SnisParsingTests(unittest.TestCase):
    def test_normalizes_municipality_and_provider_codes(self):
        self.assertEqual(parse_snis_code(110001.0, 6), "110001")
        self.assertEqual(parse_snis_code("11000111", 8), "11000111")

    def test_rejects_non_code_text(self):
        self.assertFalse(_is_municipal_data("ANO 2021:"))

    def test_normalizes_service_variations(self):
        self.assertEqual(normalize_service_type("Água"), "agua")
        self.assertEqual(normalize_service_type("Água e Esgotos"), "agua_esgoto")
        self.assertEqual(normalize_service_type("Esgoto"), "esgoto")
        self.assertIsNone(normalize_service_type(""))


class SnisSummaryTests(unittest.TestCase):
    def test_does_not_average_ambiguous_provider_values(self):
        rows = [
            {
                "cod_municipio_ibge": "1100015",
                "cod_prestador_snis": "11000111",
                "tipo_servico": "agua",
                "pct_atendimento_total_agua": 80.0,
                **{field: None for field in SELECTED_INDICATORS.values() if field != "pct_atendimento_total_agua"},
            },
            {
                "cod_municipio_ibge": "1100015",
                "cod_prestador_snis": "11000211",
                "tipo_servico": "agua",
                "pct_atendimento_total_agua": 90.0,
                **{field: None for field in SELECTED_INDICATORS.values() if field != "pct_atendimento_total_agua"},
            },
        ]
        summary = build_municipality_summary(pd.DataFrame(rows))
        self.assertTrue(summary.loc[0, "flag_valores_ambiguos"])
        self.assertTrue(pd.isna(summary.loc[0, "pct_atendimento_total_agua"]))
        self.assertEqual(summary.loc[0, "qtd_prestadores_snis"], 2)
