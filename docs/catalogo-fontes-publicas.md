# Catálogo de fontes públicas adicionais

## Objetivo

Adicionar três dimensões ao **Brasil em Camadas** sem perder rastreabilidade:

- **saúde:** estrutura disponível no território;
- **educação:** resultado educacional divulgado pelo Inep;
- **segurança:** registros de ocorrências informados pelos estados.

O recorte inicial usa uma tabela municipal por fonte e mantém o ano de referência explícito. Os indicadores não formam, automaticamente, uma medida causal de qualidade de vida.

**Status atual:** SNIS 2022, IDEB 2025, CNES e SIM/Mortalidade 2023 já estão carregados no mart municipal. A dimensão de segurança usa mortes por agressão e trânsito do SIM/MS; o adaptador de Sinesp/DNSP continua pronto para uma extensão com ocorrências policiais.

## Seleção de fontes

| Dimensão | Fonte escolhida | Granularidade | Recorte inicial | Papel no painel |
|---|---|---|---:|---|
| Saúde | CNES — Ministério da Saúde | estabelecimento e município | período mais recente disponível | oferta de serviços e infraestrutura |
| Educação | IDEB — Inep | município x etapa x rede, conforme arquivo | 2025 | resultado educacional |
| Segurança | SIM/MS — violência letal; Sinesp/DNSP como extensão | município x ano x causa/indicador | 2023 + período da fonte | mortes por agressão, trânsito e ocorrências |

### Por que estas três fontes

Elas têm órgão produtor identificável, documentação pública e chave territorial compatível com o código IBGE. Também produzem histórias visuais diferentes: o CNES responde “que estrutura existe”, o IDEB responde “qual resultado foi divulgado” e o Sinesp responde “quais registros foram reportados”.

## 1. Saúde — CNES

**Fonte oficial:** [CNES — Cadastro Nacional de Estabelecimentos de Saúde](https://dadosabertos.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude).

O CNES reúne a relação de estabelecimentos de saúde e disponibiliza recursos em formatos abertos. A primeira camada deve contar estabelecimentos por município e preservar o tipo de estabelecimento quando o arquivo permitir.

### Indicadores propostos

| Campo do produto | Definição | Unidade | Observação |
|---|---|---:|---|
| `qtd_estabelecimentos_saude` | estabelecimentos registrados no município | estabelecimentos | contagem, não capacidade de atendimento |
| `qtd_ubs` | unidades básicas, quando a classificação permitir | estabelecimentos | depende do campo oficial de tipo |
| `qtd_leitos` | leitos informados, quando o recurso escolhido trouxer o campo | leitos | não confundir com leitos efetivamente disponíveis |
| `cnes_ano_referencia` | período do arquivo | ano/mês | atualização periódica |

**Limitação:** o CNES mede registro cadastral e estrutura informada. Não mede, sozinho, acesso, qualidade, tempo de espera ou desfecho de saúde. Por isso o mart também integra o [SIM/Mortalidade](https://dadosabertos.saude.gov.br/dataset/sim), com óbitos não fetais por município de residência em 2023, além de recortes de causas externas, agressões e trânsito.

### 1.1 Saúde — SIM/Mortalidade

**Fonte oficial:** [Sistema de Informação sobre Mortalidade — SIM](https://dadosabertos.saude.gov.br/dataset/sim).

O pipeline baixa automaticamente o ZIP público de Mortalidade Geral 2023, lê os registros anonimizados em streaming e agrega pelo código IBGE do município de residência. Os indicadores de mortalidade são apresentados como registros/óbitos, não como qualidade do atendimento.

| Campo do produto | Definição | Unidade |
|---|---|---:|
| `qtd_obitos_total` | óbitos não fetais registrados | óbitos |
| `qtd_obitos_causas_externas` | causas básicas CID-10 V–Y | óbitos |
| `qtd_obitos_agressoes` | agressões CID-10 X85–Y09 e Y35–Y36 | óbitos |
| `qtd_obitos_transito` | acidentes de transporte terrestre CID-10 V00–V99 | óbitos |
| `taxa_mortalidade_agressoes_100k` | agressões / população x 100.000 | por 100 mil hab. |

## 2. Educação — IDEB municipal

**Fonte oficial:** [Resultados do IDEB — Inep](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025).

O recorte atual usa o arquivo municipal do IDEB 2025, mantendo uma linha por município e etapa. A série pode ser ampliada depois, mas a primeira integração evita calcular uma “média geral” entre anos iniciais, anos finais e ensino médio como se fossem a mesma etapa.

### Indicadores propostos

| Campo do produto | Definição | Unidade | Observação |
|---|---|---:|---|
| `ideb_anos_iniciais` | nota divulgada para a etapa | 0–10 | ausente quando não calculado/divulgado |
| `ideb_anos_finais` | nota divulgada para a etapa | 0–10 | ausente quando não calculado/divulgado |
| `ideb_ensino_medio` | nota divulgada quando houver granularidade municipal | 0–10 | cobertura pode ser menor |
| `ideb_ano_referencia` | ano da edição | ano | manter separado do Censo e do SNIS |

O [Censo Escolar](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar) fica como extensão natural para escolas, matrículas, docentes e infraestrutura. A integração deve começar pelo IDEB porque a tabela municipal é mais direta para comparação visual.

**Limitação:** ausência de IDEB não significa nota zero. A [página oficial de resultados do Inep](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025) concentra a edição mais recente e os critérios de divulgação.

## 3. Segurança — violência letal no SIM/MS e Sinesp/DNSP

O painel usa o SIM/MS para garantir uma série municipal carregada automaticamente: mortes por agressão e trânsito em 2023, classificadas pela causa básica CID-10. O Sinesp/DNSP permanece como fonte complementar para ocorrências policiais.

**Fonte oficial:** [DNSP — Base de Dados](https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/estatistica/dados-nacionais-1/dnsp-base-de-dados), com o recurso [Dados Nacionais de Segurança Pública — Municípios](https://dados.mj.gov.br/dataset/sistema-nacional-de-estatisticas-de-seguranca-publica).

O arquivo municipal do MJSP reúne indicadores informados pelos gestores estaduais de estatística. O dicionário do município deve ser arquivado junto à extração; ele define o significado dos indicadores e a classificação das ocorrências.

### Indicadores propostos

| Campo do produto | Definição | Unidade | Observação |
|---|---|---:|---|
| `qtd_homicidio_doloso` | registros de homicídio doloso | ocorrências/vítimas, conforme definição da fonte | não é probabilidade de homicídio |
| `qtd_roubo_furto_veiculos` | registros de roubo/furto de veículos, quando disponível | registros | manter indicador original separado |
| `qtd_estupro` | registros de estupro, quando disponível | registros | depende da cobertura e do período |
| `taxa_homicidio_100k` | registros divididos pela população de referência x 100.000 | por 100 mil hab. | taxa descritiva, com ressalvas de cobertura |

**Limitações:** são registros reportados, sujeitos a diferenças de registro, cobertura e revisão. A taxa por 100 mil usa população como denominador e não deve ser apresentada como risco individual. O painel mostra o período e a nota metodológica junto ao indicador.

**Status da extração:** o adaptador permanece disponível para uma próxima integração do arquivo municipal do Sinesp/DNSP. A dimensão atualmente exibida no painel usa violência letal do SIM/MS, sem preencher ausência com zero.

## Chave e compatibilidade temporal

Todas as integrações devem usar `cod_municipio_ibge` como texto de sete dígitos. Nome do município será apenas campo de apresentação.

O painel já combina Censo 2022 e SNIS 2022. As novas fontes podem usar anos diferentes:

| Fonte | Ano de referência inicial | Tratamento |
|---|---:|---|
| Censo | 2022 | base populacional e territorial |
| SNIS | 2022 | saneamento |
| IDEB | 2025 | educação |
| CNES | período mais recente do arquivo | saúde estrutural |
| Sinesp | período do arquivo municipal | segurança |

O painel deve exibir uma linha de “anos dos dados” e nunca sugerir que todos os indicadores são uma fotografia do mesmo momento.

## Camadas e contratos de saída

Cada fonte segue o mesmo fluxo:

```text
data/raw/<dimensao>/       arquivo oficial original
data/staging/<dimensao>/   arquivo extraído ou convertido
data/curated/<dimensao>/   tabela padronizada por município
data/marts/                tabela final para o painel
```

O contrato mínimo de cada tabela curada é:

- `cod_municipio_ibge` como string;
- `nome_municipio` e `sigla_uf` para conferência;
- `ano_referencia` ou `periodo_referencia`;
- indicadores numéricos sem transformar ausente em zero;
- `fonte_dataset`, `fonte_arquivo` e `data_extracao`;
- contagem de linhas, cobertura de municípios e códigos não encontrados.

## Ordem de implementação

1. Criar os adaptadores e testes unitários das três fontes.
2. Baixar/ler os arquivos oficiais sem alterar os originais.
3. Validar chaves, duplicidades, tipos e cobertura.
4. Integrar as tabelas municipais ao mart existente.
5. Exibir Saúde, Educação, Segurança e os cruzamentos na mesma página analítica.
6. Exibir fonte, ano e limitações em cada visual.
7. Usar o índice integrado das áreas como recurso comparativo, nunca como indicador oficial.

## Fontes consultadas

- [Ministério da Saúde — CNES](https://dadosabertos.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude)
- [Ministério da Saúde — SIM](https://dadosabertos.saude.gov.br/dataset/sim)
- [DATASUS — TABNET](https://datasus.saude.gov.br/informacoes-de-saude-tabnet/)
- [Inep — IDEB 2005–2025](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025)
- [Inep — Microdados do Censo Escolar](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar)
- [MJSP — DNSP, base de dados](https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/estatistica/dados-nacionais-1/dnsp-base-de-dados)
- [MJSP — Sinesp/Dados Nacionais de Segurança Pública](https://dados.mj.gov.br/dataset/sistema-nacional-de-estatisticas-de-seguranca-publica)
- [MJSP — VDE](https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/diretoria-de-gestao-e-integracao-de-informacoes-1/produtos/vde/)
