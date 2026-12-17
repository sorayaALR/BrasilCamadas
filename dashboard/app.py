"""Painel integrado do projeto Brasil em Camadas."""

from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MART_PATH = PROJECT_ROOT / "data" / "marts" / "municipios_brasil_camadas.csv"

INDICATOR_META = {
    "pct_atendimento_total_agua": {
        "label": "Atendimento total de água",
        "short": "Água",
        "better": "higher",
    },
    "pct_atendimento_urbano_agua": {
        "label": "Atendimento urbano de água",
        "short": "Água urbana",
        "better": "higher",
    },
    "pct_atendimento_total_esgoto_ref_agua": {
        "label": "Atendimento total de esgoto",
        "short": "Esgoto",
        "better": "higher",
    },
    "pct_atendimento_urbano_esgoto_ref_agua": {
        "label": "Atendimento urbano de esgoto",
        "short": "Esgoto urbano",
        "better": "higher",
    },
    "pct_atendimento_urbano_esgoto_ref_esgoto": {
        "label": "Atendimento urbano de esgoto (base esgoto)",
        "short": "Esgoto/base esgoto",
        "better": "higher",
    },
    "pct_coleta_esgoto": {
        "label": "Coleta de esgoto",
        "short": "Coleta",
        "better": "higher",
    },
    "pct_tratamento_esgoto": {
        "label": "Tratamento de esgoto",
        "short": "Tratamento",
        "better": "higher",
    },
    "pct_esgoto_tratado_ref_agua_consumida": {
        "label": "Esgoto tratado / água consumida",
        "short": "Tratado",
        "better": "higher",
    },
    "pct_perdas_distribuicao": {
        "label": "Perdas na distribuição",
        "short": "Perdas",
        "better": "lower",
    },
    "ideb_anos_iniciais": {
        "label": "IDEB — anos iniciais",
        "short": "IDEB iniciais",
        "better": "higher",
    },
    "ideb_anos_finais": {
        "label": "IDEB — anos finais",
        "short": "IDEB finais",
        "better": "higher",
    },
    "qtd_estabelecimentos_saude": {
        "label": "Estabelecimentos de saúde",
        "short": "Estab. saúde",
        "better": "higher",
    },
    "qtd_unidades_basicas": {
        "label": "Unidades básicas / centros de saúde",
        "short": "UBS / centros",
        "better": "higher",
    },
    "qtd_homicidio_doloso": {
        "label": "Homicídio doloso — registros",
        "short": "Homicídio",
        "better": "lower",
    },
    "taxa_homicidio_doloso_100k": {
        "label": "Homicídio doloso — por 100 mil",
        "short": "Taxa homicídio",
        "better": "lower",
    },
    "qtd_obitos_total": {
        "label": "Óbitos não fetais — SIM 2023",
        "short": "Óbitos totais",
        "better": "lower",
    },
    "taxa_mortalidade_100k": {
        "label": "Mortalidade geral — por 100 mil",
        "short": "Mortalidade geral",
        "better": "lower",
    },
    "qtd_obitos_agressoes": {
        "label": "Mortes por agressão — registros",
        "short": "Agressões",
        "better": "lower",
    },
    "taxa_mortalidade_agressoes_100k": {
        "label": "Mortes por agressão — por 100 mil",
        "short": "Taxa de agressões",
        "better": "lower",
    },
    "taxa_mortalidade_transito_100k": {
        "label": "Mortes no trânsito — por 100 mil",
        "short": "Taxa trânsito",
        "better": "lower",
    },
    "estabelecimentos_saude_10k": {
        "label": "Estabelecimentos de saúde por 10 mil hab.",
        "short": "Oferta de saúde",
        "better": "higher",
    },
    "ideb_medio_etapas": {
        "label": "IDEB médio — etapas disponíveis",
        "short": "IDEB médio",
        "better": "higher",
    },
    "saneamento_medio": {
        "label": "Saneamento médio — água e esgoto",
        "short": "Saneamento médio",
        "better": "higher",
    },
}

REGION_ORDER = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]

DIMENSION_CONFIG = {
    "saneamento": {
        "title": "💧 Saneamento",
        "metrics": [
            ("Água total", "pct_atendimento_total_agua", "median"),
            ("Água urbana", "pct_atendimento_urbano_agua", "median"),
            ("Esgoto total", "pct_atendimento_total_esgoto_ref_agua", "median"),
            ("Esgoto urbano", "pct_atendimento_urbano_esgoto_ref_agua", "median"),
            ("Esgoto urbano / base esgoto", "pct_atendimento_urbano_esgoto_ref_esgoto", "median"),
            ("Coleta de esgoto", "pct_coleta_esgoto", "median"),
            ("Tratamento de esgoto", "pct_tratamento_esgoto", "median"),
            ("Esgoto tratado / água", "pct_esgoto_tratado_ref_agua_consumida", "median"),
            ("Perdas na distribuição", "pct_perdas_distribuicao", "median"),
        ],
        "rankings": [
            ("pct_atendimento_total_agua", "Água total", "#2563eb"),
            ("pct_atendimento_total_esgoto_ref_agua", "Esgoto total", "#06b6d4"),
        ],
    },
    "educacao": {
        "title": "🎓 Educação",
        "metrics": [
            ("IDEB — anos iniciais", "ideb_anos_iniciais", "median"),
            ("IDEB — anos finais", "ideb_anos_finais", "median"),
            ("IDEB médio", "ideb_medio_etapas", "median"),
            ("Etapas com nota", "qtd_etapas_ideb", "sum"),
        ],
        "rankings": [
            ("ideb_anos_iniciais", "IDEB — anos iniciais", "#f97316"),
            ("ideb_anos_finais", "IDEB — anos finais", "#fb923c"),
        ],
    },
    "saude": {
        "title": "🏥 Saúde",
        "metrics": [
            ("Estabelecimentos", "qtd_estabelecimentos_saude", "sum"),
            ("Unidades básicas", "qtd_unidades_basicas", "sum"),
            ("Estabelecimentos / 10 mil", "estabelecimentos_saude_10k", "median"),
            ("Mortalidade geral / 100 mil", "taxa_mortalidade_100k", "median"),
            ("Óbitos não fetais", "qtd_obitos_total", "sum"),
        ],
        "rankings": [
            ("estabelecimentos_saude_10k", "Estabelecimentos / 10 mil", "#06b6d4"),
            ("taxa_mortalidade_100k", "Mortalidade geral / 100 mil", "#0891b2"),
        ],
    },
    "seguranca": {
        "title": "🛡️ Segurança",
        "metrics": [
            ("Homicídio doloso", "qtd_homicidio_doloso", "sum"),
            ("Homicídio doloso / 100 mil", "taxa_homicidio_doloso_100k", "median"),
            ("Roubo de veículos", "qtd_roubo_veiculos", "sum"),
            ("Furto de veículos", "qtd_furto_veiculos", "sum"),
            ("Estupro", "qtd_estupro", "sum"),
            ("Óbitos por agressão", "qtd_obitos_agressoes", "sum"),
            ("Agressões / 100 mil", "taxa_mortalidade_agressoes_100k", "median"),
            ("Óbitos no trânsito", "qtd_obitos_transito", "sum"),
            ("Trânsito / 100 mil", "taxa_mortalidade_transito_100k", "median"),
        ],
        "rankings": [
            ("taxa_homicidio_doloso_100k", "Homicídio doloso / 100 mil", "#dc2626"),
            ("taxa_mortalidade_agressoes_100k", "Agressões / 100 mil", "#ef4444"),
        ],
    },
}

FIELD_HELP = {
    "pct_atendimento_total_agua": "Percentual de atendimento total de água. Fonte: SNIS 2022.",
    "pct_atendimento_urbano_agua": "Percentual de atendimento urbano de água. Fonte: SNIS 2022.",
    "pct_atendimento_total_esgoto_ref_agua": "Percentual de atendimento total de esgoto referido à água. Fonte: SNIS 2022.",
    "pct_atendimento_urbano_esgoto_ref_agua": "Percentual de atendimento urbano de esgoto referido à água. Fonte: SNIS 2022.",
    "pct_atendimento_urbano_esgoto_ref_esgoto": "Percentual de atendimento urbano de esgoto referido ao esgoto. Fonte: SNIS 2022.",
    "pct_coleta_esgoto": "Percentual de coleta de esgoto. Fonte: SNIS 2022.",
    "pct_tratamento_esgoto": "Percentual de tratamento de esgoto. Fonte: SNIS 2022.",
    "pct_esgoto_tratado_ref_agua_consumida": "Percentual de esgoto tratado referido à água consumida. Fonte: SNIS 2022.",
    "pct_perdas_distribuicao": "Percentual de perdas na distribuição de água. Fonte: SNIS 2022.",
    "ideb_anos_iniciais": "Nota do IDEB para os anos iniciais, na escala de 0 a 10. Não é percentual. Fonte: IDEB 2025.",
    "ideb_anos_finais": "Nota do IDEB para os anos finais, na escala de 0 a 10. Não é percentual. Fonte: IDEB 2025.",
    "ideb_medio_etapas": "Média das notas do IDEB disponíveis. Escala de 0 a 10; não é percentual. Fonte: IDEB 2025.",
    "qtd_etapas_ideb": "Quantidade de etapas do IDEB com nota disponível. Fonte: IDEB 2025.",
    "qtd_estabelecimentos_saude": "Quantidade de estabelecimentos cadastrados. Fonte: CNES, 08/2026.",
    "qtd_unidades_basicas": "Quantidade de unidades básicas e centros de saúde identificados no CNES. Fonte: CNES, 08/2026.",
    "estabelecimentos_saude_10k": "Estabelecimentos de saúde por 10 mil habitantes. Fonte: CNES, 08/2026.",
    "taxa_mortalidade_100k": "Óbitos não fetais por 100 mil habitantes. Fonte: SIM 2023.",
    "qtd_obitos_total": "Quantidade de óbitos não fetais. Fonte: SIM 2023.",
    "qtd_homicidio_doloso": "Registros de homicídio doloso. Fonte: Sinesp/DNSP.",
    "taxa_homicidio_doloso_100k": "Registros de homicídio doloso por 100 mil habitantes. Fonte: Sinesp/DNSP.",
    "qtd_roubo_veiculos": "Registros de roubo de veículos. Fonte: Sinesp/DNSP.",
    "qtd_furto_veiculos": "Registros de furto de veículos. Fonte: Sinesp/DNSP.",
    "qtd_estupro": "Registros de estupro. Fonte: Sinesp/DNSP.",
    "qtd_obitos_agressoes": "Quantidade de óbitos por agressão. Fonte: SIM 2023.",
    "taxa_mortalidade_agressoes_100k": "Óbitos por agressão por 100 mil habitantes. Fonte: SIM 2023.",
    "qtd_obitos_transito": "Quantidade de óbitos em acidentes de transporte terrestre. Fonte: SIM 2023.",
    "taxa_mortalidade_transito_100k": "Óbitos em acidentes de transporte terrestre por 100 mil habitantes. Fonte: SIM 2023.",
    "saneamento_medio": "Média entre os percentuais disponíveis de água e esgoto. Fonte: SNIS 2022.",
}


def indicator_kind(field: str) -> str:
    if field.startswith("pct_"):
        return "pct"
    if field.startswith("ideb_"):
        return "score"
    if field.startswith("taxa_"):
        return "rate"
    if field == "saneamento_medio":
        return "pct"
    if field in {"ideb_medio_etapas"}:
        return "score"
    return "count"


UF_CENTROIDS = pd.DataFrame(
    [
        ("AC", -9.02, -70.81),
        ("AL", -9.57, -36.78),
        ("AP", 1.41, -51.77),
        ("AM", -3.47, -65.10),
        ("BA", -12.96, -41.70),
        ("CE", -5.20, -39.53),
        ("DF", -15.83, -47.86),
        ("ES", -19.18, -40.31),
        ("GO", -15.98, -49.86),
        ("MA", -5.42, -45.44),
        ("MT", -12.64, -55.42),
        ("MS", -20.51, -54.54),
        ("MG", -18.10, -44.38),
        ("PA", -3.79, -52.48),
        ("PB", -7.28, -36.72),
        ("PR", -24.89, -51.55),
        ("PE", -8.38, -37.86),
        ("PI", -7.72, -42.73),
        ("RJ", -22.25, -42.66),
        ("RN", -5.81, -36.59),
        ("RS", -30.17, -53.50),
        ("RO", -10.83, -63.34),
        ("RR", 2.10, -61.40),
        ("SC", -27.45, -50.52),
        ("SP", -22.19, -48.79),
        ("SE", -10.57, -37.45),
        ("TO", -10.17, -48.33),
    ],
    columns=["sigla_uf", "lat", "lon"],
)


@st.cache_data(show_spinner=False)
def load_mart(path: str, file_version: int = 0) -> pd.DataFrame:
    """Carrega a base consolidada e tipa os campos usados pelo painel."""

    frame = pd.read_csv(path)
    numeric_fields = [
        "area_km2",
        "populacao_total",
        "total_domicilios",
        "media_moradores_domicilio_particular_ocupado",
        "pct_domicilios_imputados",
        "qtd_registros_snis",
        "qtd_prestadores_snis",
        "qtd_etapas_ideb",
        "pct_cobertura_indicadores_snis",
        *INDICATOR_META,
    ]
    for field in numeric_fields:
        if field in frame.columns:
            frame[field] = pd.to_numeric(frame[field], errors="coerce")

    boolean_fields = [
        "flag_multiplos_prestadores",
        "flag_valores_ambiguos",
        "flag_valores_fora_faixa",
        "flag_snis_sem_dado",
    ]
    for field in boolean_fields:
        if field in frame.columns:
            frame[field] = (
                frame[field]
                .astype("string")
                .str.lower()
                .eq("true")
                .fillna(False)
            )

    frame["municipio_uf"] = frame["nome_municipio"].fillna("Município") + " — " + frame[
        "sigla_uf"
    ].fillna("")
    return frame


def apply_filters(
    frame: pd.DataFrame,
    regioes: list[str],
    ufs: list[str],
    somente_com_snis: bool,
) -> pd.DataFrame:
    """Aplica os filtros globais sem alterar o mart carregado em cache."""

    view = frame
    if regioes:
        view = view[view["regiao"].isin(regioes)]
    if ufs:
        view = view[view["sigla_uf"].isin(ufs)]
    if somente_com_snis:
        view = view[view["qtd_registros_snis"].fillna(0).gt(0)]
    return view.copy()


def reset_filter_state(key_prefix: str) -> None:
    """Reseta os filtros de uma aba sem interferir nas demais."""

    st.session_state[f"{key_prefix}_ufs"] = []
    st.session_state[f"{key_prefix}_only_snis"] = False
    st.session_state[f"{key_prefix}_top_n"] = 10


def available_indicators(frame: pd.DataFrame) -> list[str]:
    return [
        field
        for field in INDICATOR_META
        if field in frame.columns and frame[field].notna().any()
    ]


def format_number(value: float | int | None, decimals: int = 0) -> str:
    if value is None or pd.isna(value):
        return "—"
    if decimals == 0:
        return f"{value:,.0f}".replace(",", ".")
    return f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def format_pct(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "sem dado"
    return f"{value:.1f}%".replace(".", ",")


def format_indicator(field: str, value: float | int | None) -> str:
    kind = indicator_kind(field)
    if value is None or pd.isna(value):
        return "sem dado"
    if kind == "pct":
        return format_pct(value)
    if kind == "score":
        return f"{value:.1f}".replace(".", ",")
    if kind == "rate":
        return f"{value:.1f}".replace(".", ",") + " / 100 mil"
    if kind == "gap":
        return f"{value:.1f}".replace(".", ",") + " p.p."
    return format_number(value)


def axis_title(field: str) -> str:
    return {
        "pct": "%",
        "score": "Nota (0–10)",
        "rate": "Registros por 100 mil hab.",
        "gap": "Pontos percentuais",
        "count": "Registros / estabelecimentos",
    }[indicator_kind(field)]


def inject_style() -> None:
    st.markdown(
        """
        <style>
        .stApp { background: #f6f8fc; }
        .block-container { max-width: 1480px; padding: 2.5rem 3rem 4rem; }
        header[data-testid="stHeader"] { background: transparent; }
        section[data-testid="stSidebar"] { background: linear-gradient(180deg, #111827 0%, #172554 100%); border-right: 0; }
        section[data-testid="stSidebar"] * { color: #f8fafc; }
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #cbd5e1; }
        section[data-testid="stSidebar"] [data-baseweb="select"] > div { background: #1e293b; border-color: #475569; }
        section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] { background: #06b6d4; }
        section[data-testid="stSidebar"] [data-testid="stSlider"] [role="slider"] { background: #fbbf24; }
        .hero { position: relative; overflow: hidden; padding: 2rem 2.25rem; border-radius: 26px; background: linear-gradient(120deg, #111827 0%, #1d4ed8 62%, #7c3aed 100%); box-shadow: 0 18px 45px rgba(30, 64, 175, .20); margin-bottom: 1.5rem; }
        .hero:after { content: ""; position: absolute; width: 260px; height: 260px; border-radius: 50%; background: rgba(251, 191, 36, .22); right: -80px; top: -130px; }
        .hero .eyebrow { color: #fbbf24; font-size: .78rem; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; }
        .hero h1 { position: relative; z-index: 1; margin: .35rem 0 0; color: #fff; font-size: 2.55rem; letter-spacing: -0.04em; }
        .hero p { position: relative; z-index: 1; color: #dbeafe; margin: .55rem 0 0; font-size: 1.05rem; max-width: 760px; }
        .hero .hero-foot { position: relative; z-index: 1; display: inline-block; margin-top: 1.1rem; padding: .45rem .75rem; border-radius: 999px; background: rgba(255,255,255,.14); color: #f8fafc; font-size: .82rem; }
        .kpi-card { min-height: 126px; padding: 1.15rem 1.25rem 1rem; border: 1px solid #e2e8f0; border-top: 5px solid var(--accent); border-radius: 18px; background: #fff; box-shadow: 0 10px 24px rgba(15, 23, 42, .06); }
        .kpi-icon { font-size: 1.45rem; }
        .kpi-label { margin-top: .35rem; color: #64748b; font-size: .82rem; font-weight: 700; }
        .help-icon { display: inline-flex; align-items: center; justify-content: center; width: 1rem; height: 1rem; margin-left: .2rem; border: 1px solid #93c5fd; border-radius: 50%; color: #2563eb; background: #eff6ff; font-size: .68rem; font-weight: 800; cursor: help; vertical-align: .05rem; }
        .kpi-value { margin-top: .18rem; color: #0f172a; font-size: 1.65rem; font-weight: 800; letter-spacing: -.03em; }
        .kpi-note { margin-top: .25rem; color: #94a3b8; font-size: .75rem; }
        .section-intro { padding: .95rem 1.1rem; border-left: 4px solid #f97316; border-radius: 0 12px 12px 0; background: #fff7ed; color: #7c2d12; margin: .4rem 0 1rem; }
        .section-intro strong { color: #9a3412; }
        .dimension-title { padding: .7rem .85rem; border-radius: 13px; color: #0f172a; font-weight: 800; margin: .15rem 0 .65rem; }
        .dimension-title.sanitation { background: #eff6ff; border-left: 5px solid #2563eb; }
        .dimension-title.education { background: #fff7ed; border-left: 5px solid #f97316; }
        .dimension-title.health { background: #ecfeff; border-left: 5px solid #06b6d4; }
        .dimension-title.security { background: #fef2f2; border-left: 5px solid #ef4444; }
        .pill { display: inline-block; padding: .32rem .65rem; border-radius: 999px; background: #dbeafe; color: #1d4ed8; font-size: .78rem; font-weight: 800; }
        div[data-testid="stMetric"] { padding: .8rem 1rem; border: 1px solid #e2e8f0; border-radius: 14px; background: #fff; box-shadow: 0 6px 16px rgba(15, 23, 42, .04); }
        div[data-testid="stMetricLabel"] p { color: #64748b; }
        div[data-testid="stMetricValue"] { color: #1d4ed8; }
        .clean-table { width: 100%; border-collapse: collapse; border: 1px solid #e2e8f0; border-radius: 14px; overflow: hidden; background: #fff; }
        .clean-table th { padding: .72rem .8rem; background: #eff6ff; color: #1e3a8a; text-align: left; font-size: .78rem; font-weight: 800; }
        .clean-table td { padding: .68rem .8rem; border-top: 1px solid #e2e8f0; color: #334155; font-size: .82rem; }
        .clean-table tr:nth-child(even) td { background: #f8fafc; }
        .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; margin-bottom: 1.2rem; }
        @media (max-width: 650px) {
            .block-container { padding: 1.25rem .9rem 2.5rem; }
            .hero { padding: 1.35rem 1.2rem; border-radius: 20px; }
            .hero h1 { font-size: 2rem; line-height: 1.05; }
            .hero p { font-size: .94rem; line-height: 1.5; }
            .hero .hero-foot { font-size: .76rem; line-height: 1.4; }
            .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .65rem; }
            .kpi-card { min-height: 108px; padding: .85rem; }
            .kpi-value { font-size: 1.2rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_grid(cards: list[tuple[str, str, str, str, str, str]]) -> None:
    cards_html = "".join(
        f'<div class="kpi-card" style="--accent: {accent}"><div class="kpi-icon">{icon}</div><div class="kpi-label">{label} <span class="help-icon" title="{escape(help_text)}">?</span></div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>'
        for icon, label, value, note, accent, help_text in cards
    )
    st.markdown(f'<div class="kpi-grid">{cards_html}</div>', unsafe_allow_html=True)


def aggregate_metric(frame: pd.DataFrame, field: str, aggregation: str) -> float | None:
    if field not in frame:
        return None
    series = pd.to_numeric(frame[field], errors="coerce").dropna()
    if series.empty:
        return None
    if aggregation == "sum":
        return float(series.sum())
    return float(series.median())


def metric_help(field: str, aggregation: str = "median") -> str:
    description = FIELD_HELP.get(field, "Indicador disponível na base consolidada.")
    summary = "Soma dos valores no recorte." if aggregation == "sum" else "Valor exibido: mediana dos municípios no recorte."
    return f"{description} {summary}"


def render_summary_cards(frame: pd.DataFrame) -> None:
    render_kpi_grid([
        ("💧", "Saneamento", format_indicator("saneamento_medio", frame.get("saneamento_medio", pd.Series(dtype=float)).median()), "SNIS 2022", "#2563eb", metric_help("saneamento_medio")),
        ("🎓", "Educação", format_indicator("ideb_medio_etapas", frame.get("ideb_medio_etapas", pd.Series(dtype=float)).median()), "IDEB 2025", "#f97316", metric_help("ideb_medio_etapas")),
        ("🏥", "Saúde", format_indicator("estabelecimentos_saude_10k", frame.get("estabelecimentos_saude_10k", pd.Series(dtype=float)).median()), "CNES 08/2026", "#06b6d4", metric_help("estabelecimentos_saude_10k")),
        ("🛡️", "Segurança", format_indicator("taxa_mortalidade_agressoes_100k", frame.get("taxa_mortalidade_agressoes_100k", pd.Series(dtype=float)).median()), "SIM 2023", "#ef4444", metric_help("taxa_mortalidade_agressoes_100k")),
    ])


def render_dimension_metrics(frame: pd.DataFrame, dimension: str) -> None:
    config = DIMENSION_CONFIG[dimension]
    metrics = config["metrics"]
    for start in range(0, len(metrics), 3):
        row = metrics[start:start + 3]
        metric_columns = st.columns(len(row))
        for column, (label, field, aggregation) in zip(metric_columns, row):
            with column:
                value = aggregate_metric(frame, field, aggregation)
                st.metric(label, format_indicator(field, value), help=metric_help(field, aggregation))


def render_dimension_analysis(frame: pd.DataFrame, dimension: str, top_n: int) -> None:
    config = DIMENSION_CONFIG[dimension]
    st.markdown(f"### {config['title']}")
    render_dimension_metrics(frame, dimension)
    st.markdown("### Rankings")
    ranking_columns = st.columns(2)
    for column, (field, title, color) in zip(ranking_columns, config["rankings"]):
        with column:
            render_theme_ranking(
                frame,
                field=field,
                title=title,
                subtitle="",
                color=color,
                top_n=top_n,
                higher_is_better=True,
            )


def render_filter_controls(frame: pd.DataFrame, key_prefix: str) -> tuple[list[str], bool, int]:
    st.markdown("#### Filtros")
    uf_options = sorted(frame["sigla_uf"].dropna().unique())
    filter_col, snis_col, top_col, clear_col = st.columns([1.6, 1.4, 1.1, .75])
    with filter_col:
        selected_ufs = st.multiselect("UF", uf_options, key=f"{key_prefix}_ufs")
    with snis_col:
        only_snis = st.checkbox("Com saneamento informado", key=f"{key_prefix}_only_snis")
    with top_col:
        top_n = st.slider("Top municípios", min_value=5, max_value=20, value=10, step=5, key=f"{key_prefix}_top_n")
    with clear_col:
        st.markdown("&nbsp;", unsafe_allow_html=True)
        st.button("Limpar", key=f"{key_prefix}_clear", on_click=reset_filter_state, args=(key_prefix,))
    return selected_ufs, only_snis, top_n


def render_clean_table(frame: pd.DataFrame, formats: dict[str, str]) -> None:
    """Renderiza tabela estática sem controles automáticos em inglês."""

    table_html = (
        frame.style.format(formats, na_rep="—")
        .hide(axis="index")
        .set_table_attributes('class="clean-table"')
        .to_html()
    )
    st.markdown(table_html, unsafe_allow_html=True)


def render_dimension_snapshot(frame: pd.DataFrame) -> None:
    """Mostra os quatro blocos sem misturar os indicadores entre si."""

    st.markdown("### Resumo das dimensões")
    summary_columns = st.columns(4)
    for column, dimension in zip(summary_columns, DIMENSION_CONFIG):
        config = DIMENSION_CONFIG[dimension]
        with column:
            st.markdown(f'<div class="dimension-title">{config["title"]}</div>', unsafe_allow_html=True)
            for label, field, aggregation in config["metrics"][:3]:
                value = aggregate_metric(frame, field, aggregation)
                st.metric(label, format_indicator(field, value), help=metric_help(field, aggregation))


def _municipality_label(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["municipio_uf"] = result["nome_municipio"].fillna("Município") + " — " + result["sigla_uf"].fillna("")
    return result


def render_theme_ranking(
    frame: pd.DataFrame,
    *,
    field: str,
    title: str,
    subtitle: str,
    color: str,
    top_n: int,
    higher_is_better: bool,
) -> None:
    """Exibe um ranking municipal comparável, reduzindo ruído de cidades pequenas."""

    st.markdown(
        f'#### {escape(title)} <span class="help-icon" title="{escape(metric_help(field))}">?</span>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.caption(subtitle)
    if field not in frame:
        st.info("Sem dados")
        return
    ranking = frame.dropna(subset=[field]).copy()
    ranking = ranking[ranking["populacao_total"].ge(20_000)]
    if ranking.empty:
        st.info("Sem dados")
        return
    ranking = _municipality_label(ranking)
    ranking = ranking.sort_values(field, ascending=not higher_is_better).head(top_n)
    fig = px.bar(
        ranking.sort_values(field),
        x=field,
        y="municipio_uf",
        orientation="h",
        text=field,
        labels={field: axis_title(field), "municipio_uf": ""},
        color_discrete_sequence=[color],
    )
    kind = indicator_kind(field)
    suffix = "%" if kind == "pct" else (" / 100 mil" if kind == "rate" else "")
    fig.update_traces(
        texttemplate="%{text:.1f}" + suffix,
        textposition="outside",
        hovertemplate=f"%{{y}}<br>%{{x:.1f}}{suffix}<extra></extra>",
    )
    fig.update_layout(height=390, margin={"l": 0, "r": 28, "t": 8, "b": 0}, showlegend=False)
    if kind == "pct":
        fig.update_xaxes(range=[0, 100], ticksuffix="%")
    else:
        fig.update_xaxes(rangemode="tozero")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_quality(frame: pd.DataFrame) -> None:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Com registro SNIS", format_number(frame["qtd_registros_snis"].gt(0).sum()), help="Municípios com pelo menos um registro informado no SNIS 2022.")
    col2.metric("Com IDEB", format_number(frame.get("qtd_etapas_ideb", pd.Series(0, index=frame.index)).fillna(0).gt(0).sum()), help="Municípios com pelo menos uma etapa do IDEB 2025.")
    col3.metric("Com CNES", format_number(frame.get("qtd_estabelecimentos_saude", pd.Series(index=frame.index, dtype=float)).notna().sum()), help="Municípios com dados de estabelecimentos no CNES 08/2026.")
    col4.metric("Com violência letal", format_number(frame.get("qtd_obitos_agressoes", pd.Series(index=frame.index, dtype=float)).notna().sum()), help="Municípios com dados de óbitos por agressão no SIM 2023.")

    availability = []
    for field, meta in INDICATOR_META.items():
        if field not in frame:
            continue
        valid = int(frame[field].notna().sum())
        availability.append({"Indicador": meta["label"], "Com valor": valid, "Cobertura": valid / len(frame) * 100, "Unidade": axis_title(field)})
    availability_frame = pd.DataFrame(availability).sort_values("Cobertura", ascending=False)
    st.markdown("#### Indicadores no recorte")
    render_clean_table(availability_frame, {"Cobertura": "{:.1f}%"})


def render_sources() -> None:
    st.markdown("### Fontes")
    st.markdown(
        "[SNIS](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos-snis) · [CNES](https://dadosabertos.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude) · [SIM/Mortalidade](https://dadosabertos.saude.gov.br/dataset/sim) · [IDEB](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025) · [Sinesp](https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/estatistica)"
    )


def render_overview(frame: pd.DataFrame) -> None:
    render_summary_cards(frame)
    render_dimension_snapshot(frame)
    st.markdown("### Cobertura")
    render_quality(frame)
    render_sources()


def render_region_dashboard(frame: pd.DataFrame, region: str, top_n: int) -> None:
    st.markdown(f"## {region}")
    region_tabs = st.tabs(["Resumo", "Saneamento", "Educação", "Saúde", "Segurança"])
    with region_tabs[0]:
        render_overview(frame)
    for tab, dimension in zip(region_tabs[1:], DIMENSION_CONFIG):
        with tab:
            render_dimension_analysis(frame, dimension, top_n)


def main() -> None:
    st.set_page_config(
        page_title="Brasil em Camadas",
        page_icon="🗺️",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_style()

    if not MART_PATH.exists():
        st.error("A base consolidada ainda não está disponível para este painel.")
        st.stop()

    frame = load_mart(str(MART_PATH), MART_PATH.stat().st_mtime_ns)

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">Portfolio de dados públicos</div>
            <h1>Brasil em Camadas</h1>
            <div class="hero-foot">Censo 2022 · SNIS 2022 · IDEB 2025 · CNES 08/2026 · SIM 2023</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tabs = st.tabs(["Resumo geral", *REGION_ORDER])

    with tabs[0]:
        selected_ufs, only_snis, _ = render_filter_controls(frame, "summary")
        view = apply_filters(frame, [], selected_ufs, only_snis)
        if view.empty:
            st.warning("Nenhum município")
        else:
            render_overview(view)

    for tab, region in zip(tabs[1:], REGION_ORDER):
        with tab:
            region_frame = frame[frame["regiao"].eq(region)]
            selected_ufs, only_snis, top_n = render_filter_controls(region_frame, f"region_{region.lower().replace('-', '_')}" )
            view = apply_filters(region_frame, [region], selected_ufs, only_snis)
            if view.empty:
                st.warning("Nenhum município")
            else:
                render_region_dashboard(view, region, top_n)



if __name__ == "__main__":
    main()
