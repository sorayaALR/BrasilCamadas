# Dicionário operacional — CNES

| Campo | Definição | Unidade | Regra |
|---|---|---:|---|
| `cod_municipio_ibge` | código do município no CNES convertido de 6 para 7 dígitos via Censo | texto | sem join por nome |
| `qtd_estabelecimentos_saude` | quantidade de registros de estabelecimentos | estabelecimentos | contagem cadastral |
| `qtd_unidades_basicas` | registros com `TP_UNIDADE` 01/02 | estabelecimentos | proxy operacional; não substitui o cadastro UBS |
| `periodo_referencia_cnes` | período do arquivo baixado | AAAA-MM | separar da data de extração |

Fonte: [CNES — Cadastro Nacional de Estabelecimentos de Saúde](https://dadosabertos.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude).

O CNES descreve cadastro e estrutura informada. Esses campos não medem qualidade, acesso, tempo de espera ou desfecho clínico.
