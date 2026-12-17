# Brasil em Camadas

-------------------------- O projeto pode ser visto em https://brasilcamadas.streamlit.app ------------------------------

Projeto de portfólio que integra dados públicos para explorar desigualdade, infraestrutura, serviços públicos e segurança nos municípios brasileiros.

## Visão do projeto

O projeto integra dados públicos municipais em camadas de análise. O Censo Demográfico 2022 do IBGE fornece o contexto populacional e domiciliar; as demais fontes complementam a leitura com serviços, educação, saúde e segurança.

O catálogo de expansão registra as fontes oficiais de saúde, educação e segurança em [`docs/catalogo-fontes-publicas.md`](docs/catalogo-fontes-publicas.md). A seleção usa SNIS, CNES, SIM/Mortalidade e IDEB municipal; o Sinesp/DNSP permanece como extensão de ocorrências policiais.

O pipeline utiliza Python, pandas e ferramentas de validação para transformar arquivos oficiais em tabelas municipais rastreáveis.

## Como executar

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[data,dashboard,dev]"
```

Depois, execute o Censo:

```powershell
python scripts/ingest_censo_basico.py
```

Para executar sem novo download, usando um CSV já extraído:

```powershell
python scripts/ingest_censo_basico.py `
  --input-csv data/staging/ibge/censo_2022_basico/Agregados_por_municipios_basico_BR.csv
```

Para rodar as validações:

```powershell
python -m unittest discover -s tests -v
```

Para consolidar o componente de água e esgoto do SNIS, depois de os arquivos terem sido extraídos em `data/staging/snis`:

```powershell
.\.venv\Scripts\python.exe scripts/ingest_snis_agua_esgoto.py
```

Para abrir o painel local:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard\app.py
```

Para reconstruir o mart com as dimensões adicionais:

```powershell
.\.venv\Scripts\python.exe scripts\ingest_educacao_ideb.py
.\.venv\Scripts\python.exe scripts\ingest_saude_cnes.py
.\.venv\Scripts\python.exe scripts\ingest_saude_sim.py
.\.venv\Scripts\python.exe scripts\ingest_seguranca_sinesp.py
.\.venv\Scripts\python.exe scripts\build_mart_multicamadas.py
```

O pipeline de segurança usa o SIM/MS para mortes por agressão e trânsito e o BancoVDE/Sinesp do MJSP para ocorrências policiais. O adaptador baixa o arquivo municipal oficial do ano de referência e soma os registros mensais por município.

A aplicação traz abas para o resumo geral e para cada região brasileira. Cada região possui filtros próprios e análises separadas de saneamento, educação, saúde e segurança, mantendo o ano e a cobertura de cada fonte explícitos.

O comando produz três camadas:

- `data/curated/snis/snis_agua_esgoto_prestador.csv`: indicadores no nível original do prestador e município;
- `data/curated/snis/snis_agua_esgoto_municipio.csv`: resumo municipal sem médias artificiais;
- `data/curated/educacao/ideb_2025_municipio.csv`: IDEB municipal 2025;
- `data/curated/saude/cnes_municipio.csv`: estabelecimentos e unidades de saúde do CNES;
- `data/curated/saude/sim_municipio_2023.csv`: mortalidade municipal do SIM 2023;
- `data/curated/seguranca/sinesp_municipio.csv`: ocorrências municipais do Sinesp/DNSP;
- `data/marts/municipios_brasil_camadas.csv`: mart publicado para abrir o painel sem refazer a ingestão.

## Dados consolidados

`data/curated/ibge/censo_2022_municipio.csv` contém uma linha por município e as colunas padronizadas:

- código IBGE do município e da UF;
- nome do município, UF e região;
- área em km²;
- população total;
- total de domicílios;
- domicílios particulares, coletivos e ocupados;
- média de moradores em domicílios particulares ocupados;
- percentual de domicílios particulares ocupados imputados;
- ano de referência e origem do dado.

## Documentação

A especificação do produto, fontes, modelo de dados, indicadores e roadmap está em [`documentacao-brasil-em-camadas.md`](documentacao-brasil-em-camadas.md).
