# Brasil em Camadas

Projeto de portfólio que integra dados públicos para explorar desigualdade, infraestrutura e resultados educacionais nos municípios brasileiros.

## Primeira entrega implementada

A primeira etapa baixa e transforma o arquivo municipal básico do Censo Demográfico 2022 do IBGE. O arquivo bruto fica em `data/raw`, o CSV extraído em `data/staging` e a tabela padronizada em `data/curated`.

O pipeline inicial usa somente a biblioteca padrão do Python para facilitar a reprodução antes da adoção de DuckDB, Parquet e da camada do dashboard.

## Como executar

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

