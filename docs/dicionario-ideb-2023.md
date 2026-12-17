# Dicionário operacional — IDEB municipal 2023

| Campo | Definição | Unidade | Regra |
|---|---|---:|---|
| `cod_municipio_ibge` | código do município no arquivo do Inep, normalizado para 7 dígitos | texto | chave de integração |
| `ideb_anos_iniciais` | valor observado do IDEB na linha da rede pública | 0–10 | `-` vira ausente |
| `ideb_anos_finais` | valor observado do IDEB na linha da rede pública | 0–10 | `-` vira ausente |
| `qtd_etapas_ideb` | quantidade de etapas com nota divulgada | etapas | não é média |
| `flag_ideb_sem_dado` | nenhuma das etapas possui nota | booleano | não significa nota zero |

Fonte: [Resultados do IDEB — Inep](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025).

O arquivo utilizado é o recorte municipal de 2023 para anos iniciais e anos finais. O resultado público depende dos critérios de participação e cálculo descritos na [nota informativa do IDEB 2023](https://download.inep.gov.br/ideb/nota_informativa_ideb_2023.pdf).

