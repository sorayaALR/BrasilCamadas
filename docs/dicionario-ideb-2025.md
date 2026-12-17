# Dicionário operacional — IDEB municipal 2025

## Fonte e extração

- Fonte: [Resultados do IDEB — Inep](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025)
- Arquivos: divulgação municipal de anos iniciais e anos finais, edição 2025
- Rede usada: linha agregada da rede pública
- Unidade curada: município
- Chave: código IBGE de sete dígitos

## Indicadores curados

| Campo | Definição | Unidade |
|---|---|---:|
| `ideb_anos_iniciais` | nota divulgada para anos iniciais | 0–10 |
| `ideb_anos_finais` | nota divulgada para anos finais | 0–10 |
| `ideb_medio_etapas` | média descritiva das etapas disponíveis | 0–10 |
| `qtd_etapas_ideb` | quantidade de etapas com nota | etapas |

## Cuidados de interpretação

- O IDEB combina aprovação escolar e desempenho no Saeb; não é uma avaliação isolada de uma escola.
- Anos iniciais e anos finais permanecem separados na base curada.
- Ausência de nota significa que o resultado não foi divulgado/calculado para aquele recorte; não significa nota zero.
- A média entre etapas é usada apenas no ranking comparativo e é identificada como métrica derivada.
