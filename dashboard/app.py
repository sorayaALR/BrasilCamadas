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
        .block-container { max-width: 1440px; padding-top: 2rem; }
        [data-testid="stMetricValue"] { color: #0f766e; }
        .hero { padding: 1.2rem 1.4rem; border-radius: 18px; background: linear-gradient(135deg, #ecfdf5 0%, #eff6ff 100%); border: 1px solid #dbeafe; margin-bottom: 1rem; }
        .hero h1 { margin: 0; color: #0f172a; letter-spacing: -0.03em; }
        .hero p { color: #475569; margin: 0.45rem 0 0; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_quality(frame: pd.DataFrame) -> None:
    st.subheader("Qualidade e cobertura")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Com registro SNIS", format_number(frame["qtd_registros_snis"].gt(0).sum()))
    col2.metric("Valores ambíguos", format_number(frame["flag_valores_ambiguos"].sum()))
    col3.metric("Múltiplos prestadores", format_number(frame["flag_multiplos_prestadores"].sum()))
    col4.metric("Fora da faixa", format_number(frame["flag_valores_fora_faixa"].sum()))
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

    st.markdown(
        """
        <div class="hero">
            <h1>Brasil em Camadas</h1>
            <p>Infraestrutura, população e saneamento para entender os municípios brasileiros.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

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
        st.header("Filtros")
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
        indicator = st.selectbox(
            "Indicador principal",
            indicator_fields,
            format_func=lambda value: INDICATOR_META[value]["label"],
        )
        top_n = st.slider("Municípios no ranking", min_value=5, max_value=20, value=10, step=5)
        st.caption(f"Referência: Censo 2022 + SNIS 2022 (publicação 2023)")

    view = apply_filters(frame, selected_regions, selected_ufs, only_snis)
    if view.empty:
        st.warning("Nenhum município corresponde aos filtros selecionados.")
        st.stop()

    indicator_label = INDICATOR_META[indicator]["label"]
    indicator_values = view[indicator].dropna()
    snis_count = view["qtd_registros_snis"].fillna(0).gt(0).sum()
    coverage = view[indicator].notna().mean() * 100

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Municípios", format_number(len(view)))
    kpi2.metric("População", format_number(view["populacao_total"].sum()))
    kpi3.metric("Com SNIS", f"{format_number(snis_count)} ({format_pct(snis_count / len(view) * 100)})")
    kpi4.metric("Mediana do indicador", format_pct(indicator_values.median()))
    st.caption(f"{indicator_label}: {INDICATOR_META[indicator]['description']} Cobertura do indicador no recorte: {format_pct(coverage)}.")

    map_data = build_uf_map(view, indicator)
    left, right = st.columns([1.7, 1])
    with left:
        st.subheader("Mapa de contexto por UF")
        st.caption("Cada ponto representa a mediana dos municípios da UF; o tamanho representa a população filtrada.")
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
                hover_data={
                    "indicador": ":.1f",
                    "municipios": True,
                    "populacao": ":,.0f",
                    "lat": False,
                    "lon": False,
                },
                labels={"indicador": indicator_label, "municipios": "Municípios", "populacao": "População"},
                color_continuous_scale="Tealgrn",
                size_max=36,
            )
            map_fig.update_geos(
                scope="south america",
                projection_type="mercator",
                center={"lat": -14, "lon": -52},
                lataxis_range=[-34, 6],
                lonaxis_range=[-75, -32],
                showcountries=True,
                countrycolor="#cbd5e1",
                showland=True,
                landcolor="#f8fafc",
                showocean=True,
                oceancolor="#eff6ff",
            )
            map_fig.update_layout(height=470, margin={"l": 0, "r": 0, "t": 0, "b": 0}, coloraxis_colorbar_title="%")
            st.plotly_chart(map_fig, use_container_width=True, config={"displayModeBar": False})

    with right:
        st.subheader("Leitura rápida")
        if not indicator_values.empty:
            regional = (
                view.dropna(subset=[indicator])
                .groupby("regiao", as_index=False)[indicator]
                .median()
                .sort_values(indicator, ascending=INDICATOR_META[indicator]["better"] == "lower")
            )
            regional["regiao"] = regional["regiao"].fillna("Sem região")
            region_fig = px.bar(
                regional,
                x=indicator,
                y="regiao",
                orientation="h",
                text=indicator,
                labels={indicator: "% mediana", "regiao": "Região"},
                color=indicator,
                color_continuous_scale="Tealgrn",
            )
            region_fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            region_fig.update_layout(height=390, margin={"l": 0, "r": 20, "t": 10, "b": 0}, showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(region_fig, use_container_width=True, config={"displayModeBar": False})

    st.divider()
    st.subheader("Ranking municipal")
    best, worst = build_ranking(view, indicator, top_n)
    rank_left, rank_right = st.columns(2)
    for container, ranking, title, color in [
        (rank_left, best, "Destaques", "#0f766e"),
        (rank_right, worst, "Pontos de atenção", "#f97316"),
    ]:
        with container:
            st.markdown(f"**{title} — {indicator_label}**")
            ranking_fig = px.bar(
                ranking.sort_values(indicator),
                x=indicator,
                y="municipio_uf",
                orientation="h",
                text=indicator,
                labels={indicator: "%", "municipio_uf": ""},
            )
            ranking_fig.update_traces(marker_color=color, texttemplate="%{text:.1f}%", textposition="outside")
            ranking_fig.update_layout(height=500, margin={"l": 0, "r": 30, "t": 10, "b": 0}, showlegend=False)
            st.plotly_chart(ranking_fig, use_container_width=True, config={"displayModeBar": False})

    st.divider()
    st.subheader("Perfil municipal")
    profile_name = st.selectbox("Escolha um município", sorted(view["municipio_uf"].unique()))
    profile = view.loc[view["municipio_uf"] == profile_name].iloc[0]
    profile_left, profile_right = st.columns([1, 1.7])
    with profile_left:
        st.markdown(f"### {profile['nome_municipio']} — {profile['sigla_uf']}")
        st.write(f"**Região:** {profile['regiao']}")
        st.write(f"**População:** {format_number(profile['populacao_total'])}")
        st.write(f"**Área:** {format_number(profile['area_km2'], 1)} km²")
        st.write(f"**Prestadores SNIS:** {format_number(profile['qtd_prestadores_snis'])}")
        if profile["flag_valores_ambiguos"]:
            st.warning("Há indicadores divergentes entre prestadores; eles foram mantidos como ausentes no resumo municipal.")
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
                profile_long,
                x="Percentual",
                y="Indicador",
                color="Série",
                barmode="group",
                orientation="h",
                labels={"Percentual": "%", "Indicador": ""},
                color_discrete_map={"Município": "#0f766e", "Brasil (mediana)": "#94a3b8"},
            )
            profile_fig.update_layout(height=390, margin={"l": 0, "r": 20, "t": 10, "b": 0, "pad": 2}, legend_title_text="")
            st.plotly_chart(profile_fig, use_container_width=True, config={"displayModeBar": False})

    st.divider()
    render_quality(view)
    with st.expander("Sobre a camada de dados"):
        st.write(
            "O dashboard combina o Censo Demográfico 2022 do IBGE com o Diagnóstico de Água e Esgoto 2022 do SNIS. "
            "O mapa desta primeira versão usa pontos centrais por UF; a malha municipal detalhada será adicionada em uma próxima camada."
        )
        st.markdown(
            "Fonte SNIS: [Diagnósticos oficiais](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos-snis)"
        )


if __name__ == "__main__":
    main()
