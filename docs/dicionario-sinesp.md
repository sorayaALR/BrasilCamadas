# Dicionário operacional — Sinesp/DNSP municipal

| Campo | Definição | Unidade | Regra |
|---|---|---:|---|
| `cod_municipio_ibge` | código municipal informado ou convertido pelo Censo | texto | chave de integração |
| `qtd_homicidio_doloso` | registros de homicídio doloso na definição do dicionário do MJSP | registros | preservar o indicador original |
| `qtd_roubo_veiculos` | registros de roubo de veículos, quando disponível | registros | coluna opcional |
| `qtd_furto_veiculos` | registros de furto de veículos, quando disponível | registros | coluna opcional |
| `qtd_estupro` | registros de estupro, quando disponível | registros | coluna opcional |
| `taxa_homicidio_doloso_100k` | homicídios dolosos / população x 100.000 | por 100 mil hab. | taxa descritiva, não risco individual |

Fonte: [Dados Nacionais de Segurança Pública — Municípios](https://dados.mj.gov.br/dataset/sistema-nacional-de-estatisticas-de-seguranca-publica). A definição deve ser conferida no [dicionário municipal do MJSP](https://dados.mj.gov.br/dataset/210b9ae2-21fc-4986-89c6-2006eb4db247/resource/f29f6034-8dfc-4270-974e-ceedd18d7244/download/dicionario-de-dadosmunicipios.pdf).

Os registros são informados e consolidados pelo Sinesp VDE. Diferenças de cobertura, registro e revisão precisam ser consideradas ao comparar municípios.

