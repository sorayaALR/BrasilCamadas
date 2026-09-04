# Dicionário inicial — SNIS Água e Esgoto

**Edição:** Diagnóstico dos Serviços de Água e Esgotos 2022  
**Publicação:** 2023  
**Fonte:** [Diagnósticos SNIS — Ministério das Cidades](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos-snis)  
**Arquivo de tabelas:** `diagnostico_tematico_visao_geral_ae_snis_2023_atualizado2.zip`

## Granularidade

O arquivo original separa os indicadores por tipo de prestador e apresenta linhas no nível de **município x prestador x tipo de serviço**. A camada curada preserva essa granularidade para não ocultar situações em que mais de um prestador atende ao mesmo município.

O código municipal usado pelo SNIS tem seis dígitos. O Censo do IBGE utiliza o geocódigo municipal de sete dígitos. A integração usa os seis primeiros dígitos do código de sete posições do Censo para construir o relacionamento e grava o código final do IBGE na coluna `cod_municipio_ibge`.

## Campos de identificação

| Campo curado | Descrição |
|---|---|
| `cod_municipio_snis` | código municipal original do SNIS, seis dígitos |
| `cod_municipio_ibge` | código municipal de sete dígitos do Censo, quando encontrado |
| `nome_municipio_snis` | nome do município no SNIS |
| `sigla_uf_snis` | sigla da UF no SNIS |
| `cod_prestador_snis` | código do prestador |
| `nome_prestador` | nome do prestador |
| `sigla_prestador` | sigla do prestador |
| `abrangencia` | local, regional ou microrregional |
| `natureza_juridica` | natureza jurídica do prestador |
| `tipo_servico_original` | texto original do tipo de serviço |
| `tipo_servico` | `agua`, `esgoto` ou `agua_esgoto` |
| `ano_referencia` | 2022 |
| `ano_publicacao` | 2023 |
| `fonte_arquivo` | arquivo de origem do registro |
| `flag_valores_fora_faixa` | verdadeiro quando algum percentual do registro está fora de 0–100 |

## Indicadores selecionados

| Código SNIS | Campo curado | Unidade | Descrição |
|---|---|---:|---|
| `IN055` | `pct_atendimento_total_agua` | % | índice de atendimento total de água |
| `IN023` | `pct_atendimento_urbano_agua` | % | índice de atendimento urbano de água |
| `IN056` | `pct_atendimento_total_esgoto_ref_agua` | % | atendimento total de esgoto referido aos municípios atendidos com água |
| `IN024` | `pct_atendimento_urbano_esgoto_ref_agua` | % | atendimento urbano de esgoto referido aos municípios atendidos com água |
| `IN047` | `pct_atendimento_urbano_esgoto_ref_esgoto` | % | atendimento urbano de esgoto referido aos municípios atendidos com esgoto |
| `IN015` | `pct_coleta_esgoto` | % | índice de coleta de esgoto |
| `IN016` | `pct_tratamento_esgoto` | % | índice de tratamento de esgoto |
| `IN046` | `pct_esgoto_tratado_ref_agua_consumida` | % | esgoto tratado referido à água consumida |
| `IN049` | `pct_perdas_distribuicao` | % | índice de perdas na distribuição |

As fórmulas e os campos usados pelo órgão devem ser consultados no [Glossário de Indicadores AE2022](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos/Glossario_Indicadores_AE2022.pdf).

Na validação da edição baixada, `IN055`, `IN056`, `IN015`, `IN016`, `IN046` e `IN049` apresentaram valores em registros municipais. `IN023`, `IN024` e `IN047` permanecem no esquema para manter a rastreabilidade dos indicadores publicados, mas não apresentaram valor em registros municipais válidos nessa edição/arquivo. O dashboard deve exibir essa disponibilidade como ausência de dado, nunca como zero.

## Regra de resumo municipal

O arquivo `snis_agua_esgoto_municipio.csv` não calcula média simples entre prestadores. Para cada indicador:

- se existe um único valor não nulo, ele é preservado;
- se existem vários registros com o mesmo valor, o valor é preservado;
- se existem valores diferentes, o indicador fica ausente e `flag_valores_ambiguos` torna-se verdadeiro;
- o número de prestadores e registros é preservado;
- valores fora da faixa de 0–100 são preservados e sinalizados em `flag_valores_fora_faixa`;
- ausência de registro não é interpretada como zero.

Essa regra é conservadora e evita transformar percentuais de coberturas diferentes em uma média sem denominador adequado.
