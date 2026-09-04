# Dicionário inicial — Censo Demográfico 2022

Este documento descreve somente as colunas utilizadas na primeira transformação do projeto. A fonte original contém outras variáveis, que serão adicionadas apenas depois da conferência do dicionário oficial.

**Arquivo:** `Agregados_por_municipios_basico_BR_20260520.zip`  
**Granularidade:** uma linha por município  
**Ano de referência:** 2022  
**Separador original:** ponto e vírgula (`;`)  
**Codificação original observada:** Latin-1  
**Fonte:** [FTP oficial do IBGE](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Municipio_csv/)

## Campos de identificação e território

| Campo original | Campo curado | Definição | Tipo curado |
|---|---|---|---|
| `CD_MUN` | `cod_municipio_ibge` | código de sete dígitos do município | string |
| `NM_MUN` | `nome_municipio` | nome do município | string |
| `CD_UF` | `cod_uf_ibge` | código da unidade da federação | string |
| — | `sigla_uf` | sigla derivada do código oficial da UF | string |
| `NM_UF` | `nome_uf` | nome da unidade da federação | string |
| `CD_REGIAO` | — | código da grande região | preservado na fonte |
| `NM_REGIAO` | `regiao` | nome da grande região | string |
| `AREA_KM2` | `area_km2` | área do município em quilômetros quadrados | decimal |

## Variáveis básicas do Censo

| Campo original | Campo curado | Definição oficial resumida | Tipo curado |
|---|---|---|---|
| `v0001` | `populacao_total` | total de pessoas residentes | inteiro |
| `v0002` | `total_domicilios` | total de domicílios, incluindo particulares e coletivos | inteiro |
| `v0003` | `total_domicilios_particulares` | total de domicílios particulares | inteiro |
| `v0004` | `total_domicilios_coletivos` | total de domicílios coletivos | inteiro |
| `v0005` | `media_moradores_domicilio_particular_ocupado` | média de moradores em domicílios particulares ocupados | decimal |
| `v0006` | `pct_domicilios_imputados` | percentual de domicílios particulares ocupados imputados | decimal |
| `v0007` | `total_domicilios_particulares_ocupados` | total de domicílios particulares ocupados | inteiro |

As definições devem ser conferidas contra o material técnico do [Censo Demográfico 2022](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102136.pdf) antes de serem usadas em análises publicadas.

## Campos presentes na fonte, mas ainda não utilizados

O arquivo também apresenta `v0008` e `v0009`. Eles permanecem fora da tabela curada até que sua definição seja confirmada no dicionário correspondente à versão municipal do arquivo. Essa decisão evita atribuir significado incorreto a uma variável apenas com base no nome técnico.

## Transformações aplicadas

- códigos territoriais são mantidos como texto e preenchidos com zeros à esquerda;
- valores vazios, `.` e `-` tornam-se ausentes (`None` antes da gravação);
- números inteiros com ponto de milhar são normalizados;
- números decimais com vírgula são convertidos para ponto no CSV curado;
- nomes e textos são preservados, sem remoção de acentos;
- o ano de referência `2022` é adicionado explicitamente;
- a origem do dataset é registrada em `fonte_dataset`.

## Validação da primeira execução

- linhas lidas: 5.570;
- códigos municipais únicos: 5.570;
- duplicidades na chave municipal: 0;
- arquivo curado: `data/curated/ibge/censo_2022_municipio.csv`;
- metadados da execução: `data/curated/ibge/censo_2022_municipio.metadata.json`.

