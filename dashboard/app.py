"""Dashboard exploratório do projeto Brasil em Camadas."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MART_PATH = PROJECT_ROOT / "data" / "marts" / "municipios_censo_snis.csv"

INDICATOR_META = {
    "pct_atendimento_total_agua": {
        "label": "Atendimento total de água",
        "short": "Água",
        "better": "higher",
        "description": "Percentual de atendimento total de água informado ao SNIS.",
    },
    "pct_atendimento_urbano_agua": {
        "label": "Atendimento urbano de água",
        "short": "Água urbana",
        "better": "higher",
        "description": "Indicador urbano de água; pode não estar disponível nesta edição.",
    },
    "pct_atendimento_total_esgoto_ref_agua": {
        "label": "Atendimento total de esgoto",
        "short": "Esgoto",
        "better": "higher",
        "description": "Atendimento total de esgoto referido aos municípios atendidos com água.",
    },
    "pct_atendimento_urbano_esgoto_ref_agua": {
        "label": "Atendimento urbano de esgoto",
        "short": "Esgoto urbano",
        "better": "higher",
        "description": "Indicador urbano de esgoto referido à água; pode não estar disponível nesta edição.",
    },
    "pct_atendimento_urbano_esgoto_ref_esgoto": {
        "label": "Atendimento urbano de esgoto (base esgoto)",
        "short": "Esgoto/base esgoto",
        "better": "higher",
        "description": "Indicador urbano referido aos municípios atendidos com esgoto.",
    },
    "pct_coleta_esgoto": {
        "label": "Coleta de esgoto",
        "short": "Coleta",
        "better": "higher",
        "description": "Índice de coleta de esgoto informado ao SNIS.",
    },
    "pct_tratamento_esgoto": {
        "label": "Tratamento de esgoto",
        "short": "Tratamento",
        "better": "higher",
        "description": "Índice de tratamento de esgoto informado ao SNIS.",
    },
    "pct_esgoto_tratado_ref_agua_consumida": {
        "label": "Esgoto tratado / água consumida",
        "short": "Tratado",
        "better": "higher",
        "description": "Esgoto tratado referido ao volume de água consumida.",
    },
    "pct_perdas_distribuicao": {
        "label": "Perdas na distribuição",
        "short": "Perdas",
        "better": "lower",
        "description": "Índice de perdas na distribuição; neste indicador, menor é melhor.",
    },
}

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
def load_mart(path: str) -> pd.DataFrame:
    """Carrega o mart e tipa explicitamente os campos usados pelo dashboard."""

    frame = pd.read_csv(path)
    numeric_fields = [
        "area_km2",
        "populacao_total",
        "total_domicilios",
        "media_moradores_domicilio_particular_ocupado",
        "pct_domicilios_imputados",
        "qtd_registros_snis",
        "qtd_prestadores_snis",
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


def build_uf_map(frame: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Agrega o indicador por UF usando mediana municipal, sem média artificial."""

    grouped = (
        frame.dropna(subset=[indicator])
        .groupby(["sigla_uf", "regiao"], as_index=False)
        .agg(
            indicador=(indicator, "median"),
            municipios=("cod_municipio_ibge", "nunique"),
            populacao=("populacao_total", "sum"),
        )
    )
    return grouped.merge(UF_CENTROIDS, on="sigla_uf", how="left")


def build_ranking(frame: pd.DataFrame, indicator: str, top_n: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    ranking = frame.dropna(subset=[indicator]).copy()
    ranking["municipio_uf"] = ranking["nome_municipio"] + " — " + ranking["sigla_uf"]
    ascending = INDICATOR_META[indicator]["better"] == "lower"
    best = ranking.sort_values(indicator, ascending=ascending).head(top_n)
    worst = ranking.sort_values(indicator, ascending=not ascending).head(top_n)
    return best, worst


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
        .kpi-value { margin-top: .18rem; color: #0f172a; font-size: 1.65rem; font-weight: 800; letter-spacing: -.03em; }
        .kpi-note { margin-top: .25rem; color: #94a3b8; font-size: .75rem; }
        .section-intro { padding: .95rem 1.1rem; border-left: 4px solid #f97316; border-radius: 0 12px 12px 0; background: #fff7ed; color: #7c2d12; margin: .4rem 0 1rem; }
        .section-intro strong { color: #9a3412; }
        .pill { display: inline-block; padding: .32rem .65rem; border-radius: 999px; background: #dbeafe; color: #1d4ed8; font-size: .78rem; font-weight: 800; }
        div[data-testid="stMetric"] { padding: .8rem 1rem; border: 1px solid #e2e8f0; border-radius: 14px; background: #fff; box-shadow: 0 6px 16px rgba(15, 23, 42, .04); }
        div[data-testid="stMetricLabel"] p { color: #64748b; }
        div[data-testid="stMetricValue"] { color: #1d4ed8; }
        .stTabs [data-baseweb="tab-list"] { gap: .5rem; border-bottom: 1px solid #dbe4f0; }
        .stTabs [data-baseweb="tab"] { height: 3rem; padding: 0 1rem; color: #64748b; font-weight: 700; }
        .stTabs [aria-selected="true"] { color: #1d4ed8; border-bottom-color: #f97316; }
        div[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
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
            .stTabs [data-baseweb="tab"] { padding: 0 .45rem; font-size: .76rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_grid(cards: list[tuple[str, str, str, str, str]]) -> None:
    cards_html = "".join(
        f'<div class="kpi-card" style="--accent: {accent}"><div class="kpi-icon">{icon}</div><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>'
        for icon, label, value, note, accent in cards
    )
    st.markdown(f'<div class="kpi-grid">{cards_html}</div>', unsafe_allow_html=True)


def render_quality(frame: pd.DataFrame) -> None:
    st.markdown(
        '<div class="section-intro"><strong>Como ler:</strong> qualidade aqui significa saber onde existe dado, onde há conflito entre prestadores e onde o valor precisa de revisão.</div>',
        unsafe_allow_html=True,
    )
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Com registro SNIS", format_number(frame["qtd_registros_snis"].gt(0).sum()))
    col2.metric("Valores ambíguos", format_number(frame["flag_valores_ambiguos"].sum()))
    col3.metric("Múltiplos prestadores", format_number(frame["flag_multiplos_prestadores"].sum()))
    col4.metric("Fora da faixa", format_number(frame["flag_valores_fora_faixa"].sum()))

    availability = []
    for field, meta in INDICATOR_META.items():
        if field not in frame:
            continue
        valid = int(frame[field].notna().sum())
        availability.append({"Indicador": meta["label"], "Com valor": valid, "Cobertura": valid / len(frame) * 100})
    availability_frame = pd.DataFrame(availability).sort_values("Cobertura", ascending=False)
    st.markdown("#### Disponibilidade dos indicadores no recorte")
    st.dataframe(
        availability_frame.style.format({"Cobertura": "{:.1f}%"}),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        "Ausência de registro e ausência de indicador são mantidas como dados ausentes. "
        "Valores divergentes entre prestadores não são promediados."
    )


def main() -> None:
    st.set_page_config(
        page_title="Brasil em Camadas",
        page_icon="🗺️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_style()

    if not MART_PATH.exists():
        st.error(
            "Mart não encontrado. Execute primeiro `scripts/ingest_censo_basico.py` "
            "e `scripts/ingest_snis_agua_esgoto.py`."
        )
        st.stop()

    frame = load_mart(str(MART_PATH))
    indicator_fields = available_indicators(frame)
    if not indicator_fields:
        st.error("Nenhum indicador SNIS com valor foi encontrado no mart.")
        st.stop()

    with st.sidebar:
        st.markdown("## Controles do painel")
        st.caption("Escolha um recorte para explorar as diferenças entre os municípios.")
        region_options = sorted(frame["regiao"].dropna().unique())
        selected_regions = st.multiselect(
            "Região",
            region_options,
            default=[],
            help="Deixe vazio para visualizar todas as regiões.",
        )
        uf_options = sorted(frame["sigla_uf"].dropna().unique())
        selected_ufs = st.multiselect(
            "UF",
            uf_options,
            default=[],
            help="Deixe vazio para visualizar todas as UFs.",
        )
        only_snis = st.checkbox("Somente municípios com registro SNIS", value=False)
        st.divider()
        st.markdown("### O que comparar")
        indicator = st.selectbox(
            "Indicador principal",
            indicator_fields,
            format_func=lambda value: INDICATOR_META[value]["label"],
        )
        top_n = st.slider("Municípios no ranking", min_value=5, max_value=20, value=10, step=5)
        st.caption("Vazio nos filtros = Brasil inteiro")

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">Painel de dados públicos · edição exploratória</div>
            <h1>Brasil em Camadas</h1>
            <p>Uma leitura visual de população, território e saneamento — com contexto suficiente para comparar sem esconder a qualidade do dado.</p>
            <div class="hero-foot">Censo 2022 + SNIS 2022 · 5.570 municípios</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    view = apply_filters(frame, selected_regions, selected_ufs, only_snis)
    if view.empty:
        st.warning("Nenhum município corresponde aos filtros selecionados.")
        st.stop()

    indicator_label = INDICATOR_META[indicator]["label"]
    indicator_values = view[indicator].dropna()
    snis_count = view["qtd_registros_snis"].fillna(0).gt(0).sum()
    coverage = view[indicator].notna().mean() * 100
    render_kpi_grid([
        ("🏘️", "Municípios no recorte", format_number(len(view)), "unidades territoriais", "#f97316"),
        ("👥", "População", format_number(view["populacao_total"].sum()), "Censo Demográfico 2022", "#06b6d4"),
        ("💧", "Com registro SNIS", f"{format_number(snis_count)}", f"{format_pct(snis_count / len(view) * 100)} do recorte", "#8b5cf6"),
        ("📊", "Mediana do indicador", format_pct(indicator_values.median()), f"{format_pct(coverage)} dos municípios com valor", "#ec4899"),
    ])

    st.markdown(
        f'<div class="section-intro"><strong>{indicator_label}</strong> · {INDICATOR_META[indicator]["description"]} <span class="pill">{"maior é melhor" if INDICATOR_META[indicator]["better"] == "higher" else "menor é melhor"}</span></div>',
        unsafe_allow_html=True,
    )

    overview_tab, ranking_tab, profile_tab, quality_tab = st.tabs(["🧭 Visão geral", "🏆 Ranking", "🔎 Perfil", "🧪 Qualidade"])

    with overview_tab:
        map_data = build_uf_map(view, indicator)
        left, right = st.columns([1.55, 1])
        with left:
            st.markdown("### Onde o indicador muda mais?")
            st.caption("O ponto representa a mediana dos municípios da UF; o tamanho representa a população filtrada.")
            if map_data.empty:
                st.info("Não há valores suficientes para desenhar o mapa deste indicador.")
            else:
                map_fig = px.scatter_geo(
                    map_data,
                    lat="lat",
                    lon="lon",
                    color="indicador",
                    size="populacao",
                    hover_name="sigla_uf",
                    hover_data={"indicador": ":.1f", "municipios": True, "populacao": ":,.0f", "lat": False, "lon": False},
                    labels={"indicador": indicator_label, "municipios": "Municípios", "populacao": "População"},
                    color_continuous_scale=["#06d6a0", "#3a86ff", "#8338ec", "#ff006e"],
                    size_max=36,
                )
                map_fig.update_geos(
                    scope="south america", projection_type="mercator", center={"lat": -14, "lon": -52},
                    lataxis_range=[-34, 6], lonaxis_range=[-75, -32], showcountries=True,
                    countrycolor="#94a3b8", showland=True, landcolor="#eef2ff", showocean=True, oceancolor="#dbeafe",
                )
                map_fig.update_layout(height=510, margin={"l": 0, "r": 0, "t": 0, "b": 0}, coloraxis_colorbar_title="%")
                st.plotly_chart(map_fig, use_container_width=True, config={"displayModeBar": False})

        with right:
            st.markdown("### Comparação por região")
            st.caption("Mediana municipal por região, mantendo cada município como uma observação.")
            if not indicator_values.empty:
                regional = view.dropna(subset=[indicator]).groupby("regiao", as_index=False)[indicator].median()
                regional["regiao"] = regional["regiao"].fillna("Sem região")
                regional["ordem"] = regional["regiao"].map({name: index for index, name in enumerate(["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"])})
                regional = regional.sort_values("ordem")
                region_fig = px.bar(
                    regional, x=indicator, y="regiao", orientation="h", text=indicator, color="regiao",
                    labels={indicator: "% mediana", "regiao": "Região"}, color_discrete_map={
                        "Norte": "#06b6d4", "Nordeste": "#f97316", "Centro-Oeste": "#84cc16", "Sudeste": "#6366f1", "Sul": "#ec4899"
                    },
                )
                region_fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
                region_fig.update_layout(height=425, margin={"l": 0, "r": 20, "t": 10, "b": 0}, showlegend=False)
                region_fig.update_xaxes(range=[0, 100], ticksuffix="%")
                st.plotly_chart(region_fig, use_container_width=True, config={"displayModeBar": False})

    with ranking_tab:
        st.markdown("### Municípios que se destacam no recorte")
        positive_direction = "maior valor" if INDICATOR_META[indicator]["better"] == "higher" else "menor valor"
        st.caption(f"{indicator_label} · {positive_direction} aparece como destaque positivo.")
        best, worst = build_ranking(view, indicator, top_n)
        rank_left, rank_right = st.columns(2)
        for container, ranking, title, color in [
            (rank_left, best, "Destaques positivos", "#06b6a4"),
            (rank_right, worst, "Pontos de atenção", "#f97316"),
        ]:
            with container:
                st.markdown(f"#### {title}")
                ranking_fig = px.bar(
                    ranking.sort_values(indicator), x=indicator, y="municipio_uf", orientation="h",
                    labels={indicator: "%", "municipio_uf": ""},
                )
                ranking_fig.update_traces(marker_color=color, hovertemplate="%{y}<br>%{x:.1f}%<extra></extra>")
                ranking_fig.update_layout(height=485, margin={"l": 0, "r": 18, "t": 10, "b": 0}, showlegend=False)
                ranking_fig.update_xaxes(range=[min(0, float(ranking[indicator].min()) - 1), 100], ticksuffix="%")
                st.plotly_chart(ranking_fig, use_container_width=True, config={"displayModeBar": False})

    with profile_tab:
        st.markdown("### Compare um município com o Brasil")
        st.caption("A linha cinza mostra a mediana nacional de cada indicador disponível.")
        profile_name = st.selectbox("Escolha um município", sorted(view["municipio_uf"].unique()))
        profile = view.loc[view["municipio_uf"] == profile_name].iloc[0]
        profile_left, profile_right = st.columns([.9, 1.7])
        with profile_left:
            st.markdown(f"#### {profile['nome_municipio']} — {profile['sigla_uf']}")
            st.write(f"**Região:** {profile['regiao']}")
            st.write(f"**População:** {format_number(profile['populacao_total'])}")
            st.write(f"**Área:** {format_number(profile['area_km2'], 1)} km²")
            st.write(f"**Prestadores SNIS:** {format_number(profile['qtd_prestadores_snis'])}")
            if profile["flag_valores_ambiguos"]:
                st.warning("Há indicadores divergentes entre prestadores.")
            if profile["flag_valores_fora_faixa"]:
                st.warning("Há pelo menos um valor fora da faixa esperada de 0–100.")
        with profile_right:
            profile_rows = []
            for field, meta in INDICATOR_META.items():
                value = profile.get(field)
                if pd.notna(value):
                    profile_rows.append({"Indicador": meta["short"], "Município": value, "Brasil (mediana)": frame[field].median()})
            profile_frame = pd.DataFrame(profile_rows)
            if profile_frame.empty:
                st.info("Este município não possui indicadores SNIS disponíveis no recorte.")
            else:
                profile_long = profile_frame.melt("Indicador", var_name="Série", value_name="Percentual")
                profile_fig = px.bar(
                    profile_long, x="Percentual", y="Indicador", color="Série", barmode="group", orientation="h",
                    labels={"Percentual": "%", "Indicador": ""}, color_discrete_map={"Município": "#3a86ff", "Brasil (mediana)": "#c4b5fd"},
                )
                profile_fig.update_layout(height=410, margin={"l": 0, "r": 20, "t": 10, "b": 0}, legend_title_text="")
                profile_fig.update_xaxes(range=[0, 100], ticksuffix="%")
                st.plotly_chart(profile_fig, use_container_width=True, config={"displayModeBar": False})

    with quality_tab:
        st.markdown("### Transparência do dado")
        render_quality(view)
        with st.expander("Sobre as fontes e as regras de consolidação"):
            st.write(
                "O dashboard combina o Censo Demográfico 2022 do IBGE com o Diagnóstico de Água e Esgoto 2022 do SNIS. "
                "O mapa desta versão usa pontos centrais por UF; a malha municipal detalhada será adicionada em uma próxima camada."
            )
            st.markdown("Fonte SNIS: [Diagnósticos oficiais](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos-snis)")


if __name__ == "__main__":
    main()
