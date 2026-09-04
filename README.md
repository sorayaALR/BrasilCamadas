# Brasil em Camadas

Projeto de portfólio que integra dados públicos para explorar desigualdade, infraestrutura e resultados educacionais nos municípios brasileiros.

## Primeira entrega implementada

A primeira etapa baixa e transforma o arquivo municipal básico do Censo Demográfico 2022 do IBGE. O arquivo bruto fica em `data/raw`, o CSV extraído em `data/staging` e a tabela padronizada em `data/curated`.

O pipeline inicial usa somente a biblioteca padrão do Python. A integração do SNIS usa pandas e xlrd para ler as planilhas oficiais antigas no formato `.xls`.

## Como executar

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[data,dev]"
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

Para abrir o dashboard local:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard\app.py
```

A primeira versão traz filtros por região e UF, mapa de contexto por UF, ranking municipal, perfil comparativo e bloco de qualidade dos dados.

O comando produz três camadas:

- `data/curated/snis/snis_agua_esgoto_prestador.csv`: indicadores no nível original do prestador e município;
- `data/curated/snis/snis_agua_esgoto_municipio.csv`: resumo municipal sem médias artificiais;
- `data/marts/municipios_censo_snis.csv`: Censo 2022 integrado ao resumo municipal do SNIS.

## Saída da primeira etapa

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
