# Dicionário — SIM/Mortalidade 2023

## Fonte e extração

- Fonte: [Portal de Dados Abertos do SUS — SIM](https://dadosabertos.saude.gov.br/dataset/sim)
- Arquivo: `Mortalidade_Geral_2023_csv.zip`
- Unidade original: registro anonimizado de óbito
- Unidade curada: município de residência
- Ano do fenômeno: 2023
- Denominador das taxas: população municipal do Censo 2022

## Indicadores curados

| Campo | Definição | Regra |
|---|---|---|
| `qtd_obitos_total` | óbitos não fetais | `TIPOBITO = 2` |
| `qtd_obitos_causas_externas` | causas externas | causa básica CID-10 iniciada por V, W, X ou Y |
| `qtd_obitos_agressoes` | mortes por agressão | CID-10 X85–X99, Y00–Y09 e Y35–Y36 |
| `qtd_obitos_transito` | acidentes de transporte terrestre | CID-10 V00–V99 |
| `taxa_mortalidade_100k` | óbitos totais / população x 100.000 | calculada no mart |
| `taxa_mortalidade_agressoes_100k` | agressões / população x 100.000 | calculada no mart |
| `taxa_mortalidade_transito_100k` | trânsito / população x 100.000 | calculada no mart |

## Cuidados de interpretação

- O SIM mede mortalidade registrada, não atendimento, qualidade hospitalar ou risco individual.
- A dimensão de segurança usa violência letal derivada do SIM/MS. Ela não substitui ocorrências policiais do Sinesp/DNSP.
- Municípios pequenos podem ter taxas instáveis; os rankings usam população mínima de 20 mil habitantes.
- Ausência de registro válido permanece ausente e não vira zero.
