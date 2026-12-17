# Brasil em Camadas

## Desigualdade, infraestrutura e qualidade de vida nos municípios brasileiros

**Status:** Documento consolidado da aplicação
**Versão:** 1.0
**Data:** 2026-09-04  
**Escopo:** Brasil, análise municipal, painel web interativo

## 1. Resumo executivo

O **Brasil em Camadas** será um projeto de dados para portfólio que integra bases públicas de diferentes órgãos para responder a uma pergunta simples e relevante:

> Como variam as condições de vida, a infraestrutura de saneamento e os resultados educacionais entre os municípios brasileiros?

A aplicação é um painel interativo com mapa, rankings, comparações e perfil territorial dos municípios. A análise é **descritiva**: mostra padrões, diferenças e lacunas de cobertura, mas não afirma que uma variável causa outra.

O projeto foi desenhado para demonstrar:

- coleta e organização de dados públicos;
- integração de fontes com diferentes anos, formatos e definições;
- modelagem analítica por município e ano;
- geovisualização;
- criação de métricas transparentes;
- tratamento explícito de dados ausentes;
- storytelling para tomada de decisão;
- publicação de um produto reproduzível.

## 2. Problema e público

### Problema

Dados públicos relevantes estão espalhados em portais diferentes, com estruturas, periodicidades e níveis de cobertura distintos. Isso dificulta responder perguntas como:

- quais municípios combinam bons resultados educacionais e maior cobertura de serviços;
- onde estão os maiores gaps de infraestrutura;
- como um município se compara a outros semelhantes;
- quais conclusões são confiáveis e quais são limitadas pela ausência de dados.

### Público principal

- recrutadores e gestores contratantes avaliando capacidade analítica;
- pessoas interessadas em dados públicos e políticas públicas;
- usuários que desejam comparar municípios de forma visual e transparente.

### Público principal

Uma pessoa que escolhe um município, estado ou região e quer entender rapidamente seu perfil, seus indicadores e sua posição relativa no Brasil.

## 3. Objetivos

### Objetivo geral

Construir um painel municipal confiável, visualmente atraente e tecnicamente reproduzível para explorar desigualdades de acesso a serviços e diferenças educacionais no Brasil.

### Objetivos específicos

1. Criar uma tabela analítica municipal com uma chave territorial comum.
2. Integrar o Censo Demográfico 2022, o SNIS e indicadores educacionais do Inep.
3. Disponibilizar mapas coropléticos e comparações entre municípios.
4. Definir métricas com fórmula, unidade, fonte, ano de referência e limitações.
5. Exibir cobertura e ausência de dados em vez de ocultá-las.
6. Publicar código, documentação e instruções de reprodução.

## 4. Perguntas analíticas

As perguntas abaixo orientam o painel e evitam a criação de gráficos sem propósito.

### Visão nacional

- Como os indicadores se distribuem entre as regiões e estados?
- Quais dimensões apresentam maior desigualdade entre municípios?
- Quais estados possuem maior proporção de municípios com dados disponíveis?

### Perfil municipal

- Qual é o perfil demográfico e socioeconômico do município?
- Qual é a situação de abastecimento de água, esgotamento sanitário e resíduos sólidos?
- Como os indicadores educacionais se comportam no município?
- Em quais dimensões o município está acima ou abaixo do benchmark escolhido?

### Comparação

- Como o município se compara à média do estado, da região e a municípios de porte semelhante?
- Existe associação descritiva entre rendimento, saneamento e desempenho educacional?
- Quais municípios têm dados insuficientes para uma comparação responsável?

### Comunicação responsável

- O que é uma diferença observada e o que seria uma conclusão causal não suportada pelos dados?
- Quais indicadores não são diretamente comparáveis por terem anos ou metodologias diferentes?

## 5. Fontes de dados

### 5.1 Base principal: Censo Demográfico 2022 — IBGE

**Papel:** base de referência territorial, populacional e domiciliar.

**Dados integrados nesta camada:**

- população residente;
- distribuição demográfica selecionada;
- características dos domicílios;
- variáveis de rendimento disponíveis no agregado escolhido;
- acesso a serviços e características urbanísticas disponíveis na divulgação municipal;
- identificador do município e unidade da federação.

**Formato preferencial:** CSV para processamento automatizado; XLSX apenas para inspeção ou conferência.

**Granularidade:** município, com ano de referência 2022.

**Fonte oficial:** [Censo Demográfico 2022 — resultados e arquivos do IBGE](https://www.ibge.gov.br/estatisticas/sociais/trabalho/22827-censo-demografico-2022.html?edicao=41852&t=resultados).

**Observação:** o Censo possui muitas divulgações e arquivos. Antes da implementação, cada variável usada deve ser registrada com nome oficial, código da tabela, arquivo de origem e definição do dicionário.

### 5.2 Geografia: Malha Municipal Digital — IBGE

**Papel:** desenhar o mapa e garantir que a geometria esteja ligada ao mesmo código territorial usado nas tabelas.

**Dados esperados:**

- geometria municipal;
- código IBGE do município;
- nome do município;
- UF e demais atributos territoriais relevantes.

**Formato preferencial:** GeoPackage ou Shapefile convertido para GeoParquet durante o pipeline.

**Fonte oficial:** [Malhas territoriais — IBGE](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html?edicao=36516&t=acesso-ao-produto).

**Regra:** a versão da malha deve ser registrada e mantida compatível com os códigos da versão das tabelas analíticas. Municípios, Distrito Federal, Fernando de Noronha e áreas operacionais não devem ser misturados silenciosamente.

### 5.3 Saneamento: SNIS — Ministério das Cidades

**Papel:** complementar o Censo com informações operacionais e indicadores de abastecimento de água, esgotamento sanitário, resíduos sólidos e, quando viável, drenagem.

**Dados integrados nesta camada:**

- cobertura de abastecimento de água;
- cobertura de coleta e tratamento de esgoto;
- informações selecionadas de resíduos sólidos;
- população atendida e denominadores, sempre que disponíveis;
- ano de referência;
- município, prestador e componente do serviço.

**Granularidade:** município x ano x componente; alguns registros podem estar no nível do prestador. O pipeline precisa documentar como registros de prestadores serão agregados ou selecionados.

**Fonte oficial:** [SNIS — Ministério das Cidades](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis).

**Limitação importante:** o SNIS informa que os dados são coletados anualmente junto a municípios e prestadores, e a cobertura pode variar por componente e ano. Ausência de registro não deve ser convertida automaticamente em zero. A cobertura aparece no painel.

**Implementação desta fase:** a primeira integração usa as tabelas do Diagnóstico de Água e Esgoto 2022, publicado em 2023. Foram selecionados os indicadores `IN055`, `IN023`, `IN056`, `IN024`, `IN047`, `IN015`, `IN016`, `IN046` e `IN049`. O detalhe por prestador é preservado; no resumo municipal, valores diferentes entre prestadores são sinalizados como ambíguos e não são promediados.

**Disponibilidade observada:** na edição oficial processada, `IN055`, `IN056`, `IN015`, `IN016`, `IN046` e `IN049` possuem valores em registros municipais válidos. `IN023`, `IN024` e `IN047` foram mantidos no esquema por rastreabilidade, mas não apresentaram valores municipais válidos; essa ausência é tratada como dado ausente no painel, e não como zero.

**Controle adicional:** percentuais fora de 0–100 não são corrigidos automaticamente. Eles permanecem no dado curado e recebem a flag `flag_valores_fora_faixa` para inspeção e transparência no painel.

**Painel entregue:** a aplicação usa o mart `data/marts/municipios_brasil_camadas.csv` e apresenta, em uma única página, filtros por região/UF, indicadores separados e cruzados, mapa de contexto com mediana por UF, rankings municipais por área e bloco de qualidade. A malha municipal detalhada permanece como extensão geográfica.

### 5.4 Educação: IDEB e Censo Escolar — Inep

**Papel:** representar resultados educacionais e, opcionalmente, estrutura da educação básica.

**Escolha atual:** usar o **IDEB 2025** por município e etapa, adicionando variáveis simples do Censo Escolar em uma extensão posterior.

**Dados esperados:**

- IDEB por município, etapa e rede quando disponível;
- ano do indicador;
- situação de divulgação ou ausência de resultado;
- opcionalmente, matrículas, escolas, docentes e infraestrutura escolar do Censo Escolar.

**Fontes oficiais:**

- [Resultados do IDEB — Inep](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados);
- [Microdados do Censo Escolar — Inep](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar).

**Limitações:** o IDEB é divulgado apenas quando os critérios de participação e cálculo são atendidos. Um município sem IDEB divulgado não deve ser rankeado como se tivesse desempenho zero. A nota técnica do IDEB deve ser consultada e arquivada junto ao projeto.

### 5.5 Saúde — CNES e DATASUS

**Papel:** acrescentar uma dimensão de saúde pública ao painel, começando pela estrutura cadastrada no território.

**Escolha atual:** usar o [CNES — Cadastro Nacional de Estabelecimentos de Saúde](https://dadosabertos.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude) para contar estabelecimentos por município e, quando o arquivo escolhido permitir, UBS e leitos.

**Interpretação:** o CNES representa cadastro e estrutura informada; não mede sozinho acesso, qualidade, tempo de espera ou desfechos de saúde. O painel complementa a estrutura com o [SIM/Mortalidade](https://dadosabertos.saude.gov.br/dataset/sim), usando óbitos não fetais de 2023 por município de residência e recortes de causas externas, agressões e trânsito.

**Indicadores derivados:** taxas de mortalidade por 100 mil habitantes usam a população do Censo 2022 como denominador. São medidas descritivas e não substituem indicadores oficiais de risco ou qualidade assistencial.

### 5.6 Segurança — Sinesp/DNSP

**Papel:** apresentar violência letal por município com uma fonte nacional comparável, mantendo o período e a causa original preservados. Ocorrências policiais do Sinesp/DNSP ficam como extensão complementar.

**Fonte oficial:** [Dados Nacionais de Segurança Pública — Municípios](https://dados.mj.gov.br/dataset/sistema-nacional-de-estatisticas-de-seguranca-publica), do Ministério da Justiça e Segurança Pública.

**Página oficial de distribuição:** [DNSP — Base de Dados](https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/estatistica/dados-nacionais-1/dnsp-base-de-dados).

**Indicadores iniciais:** mortes por agressão e mortes no trânsito, derivados da causa básica CID-10 nos microdados anonimizados do SIM/MS. As taxas por 100 mil habitantes são calculadas somente na camada analítica, usando população de referência e mantendo a contagem original.

**Limitação:** os dados são registros reportados pelos estados e podem refletir diferenças de cobertura, registro e revisão. Não serão apresentados como probabilidade ou como medida isolada de risco individual.

**Status da integração:** o SIM/MS já está baixado, agregado e integrado ao mart para todos os 5.570 municípios. O adaptador do XLSX municipal Sinesp/DNSP e seus testes continuam prontos, mas a fonte policial legada depende de disponibilidade do portal.

## 6. Decisão de período

O projeto terá dois tipos de tempo:

1. **Ano de referência do fenômeno:** por exemplo, Censo 2022, SNIS 2022, IDEB 2025 e SIM 2023.
2. **Data de publicação ou extração:** momento em que o arquivo foi baixado ou consultado.

O painel deve deixar claro quando os anos não coincidem e não deve apresentar os indicadores como se fossem uma fotografia do mesmo período.

### Recorte de referência

| Fonte | Recorte inicial | Uso |
|---|---:|---|
| IBGE Censo | 2022 | população, domicílios, rendimento e contexto |
| IBGE Malha | versão compatível com 2022 | mapa e chave geográfica |
| SNIS | 2022 ou edição estável mais próxima documentada | saneamento |
| Inep IDEB | 2025 | educação |
| Ministério da Saúde CNES | período mais recente do arquivo | estrutura de saúde |
| Ministério da Saúde SIM | 2023 | mortalidade e violência letal |
| MJSP Sinesp/DNSP | período do arquivo municipal | registros de segurança |

Na implementação, o ano do SNIS deve ser confirmado a partir do arquivo efetivamente baixado. O documento deve ser atualizado com o nome exato da edição escolhida.

## 7. Chave de integração

### Chave principal

Usar o **código IBGE de sete dígitos do município** como chave de integração.

### Regras de padronização

- armazenar o código como texto, nunca como número;
- completar com zeros à esquerda quando necessário;
- remover pontuação e espaços;
- manter o nome original da fonte em uma coluna separada;
- usar uma dimensão mestre `dim_municipio` para nomes, UF, região e geometria;
- não fazer join apenas pelo nome do município;
- registrar exceções territoriais e códigos não encontrados;
- manter `ano_referencia` separado de `data_extracao`.

### Dimensão territorial proposta

| Campo | Tipo | Descrição |
|---|---|---|
| `cod_municipio_ibge` | string | chave de sete dígitos |
| `nome_municipio` | string | nome padronizado para exibição |
| `sigla_uf` | string | unidade da federação |
| `nome_uf` | string | nome completo da UF |
| `regiao` | string | Norte, Nordeste, Centro-Oeste, Sudeste ou Sul |
| `tipo_entidade` | string | município, DF, distrito estadual ou área especial |
| `geometry` | geometry | geometria municipal |
| `versao_malha` | string | versão utilizada |

## 8. Modelo de dados analítico

### Camadas do pipeline

```text
raw/          arquivos originais, sem alterações
staging/      arquivos padronizados e tipados
curated/      tabelas limpas por fonte
marts/        tabelas prontas para o painel
docs/         dicionários, notas técnicas e decisões
```

### Tabelas sugeridas

#### `dim_municipio`

Dimensão mestre com geografia, nomes, UF, região e metadados territoriais.

#### `fct_censo_municipio`

Uma linha por município e ano do Censo, com as variáveis selecionadas e seus metadados.

#### `fct_snis_municipio`

Uma linha por município, ano de referência e componente do saneamento. Quando houver mais de um prestador, preservar o nível do prestador em uma tabela auxiliar antes da agregação.

#### `fct_ideb_municipio`

Uma linha por município, ano, etapa e rede, conforme a granularidade do arquivo oficial.

#### `fct_indicadores_municipio`

Tabela final para consumo do painel, com indicadores normalizados, referências de comparação, flags de cobertura e campos de apresentação.

#### `dim_indicador`

Dicionário operacional dos indicadores: nome, definição, fórmula, unidade, fonte, ano, denominador, direção e limitações.

## 9. Indicadores iniciais

Os nomes abaixo são nomes de produto. Os códigos e variáveis oficiais devem ser preenchidos após a inspeção dos dicionários das bases.

| Indicador | Definição inicial | Unidade | Direção |
|---|---|---:|---|
| `populacao_total` | população residente do município | pessoas | neutra |
| `densidade_demografica` | população dividida pela área territorial | hab./km² | neutra |
| `rendimento_medio` | medida de rendimento escolhida no arquivo do Censo | R$ ou R$ per capita | maior é melhor, com ressalvas |
| `cobertura_agua` | percentual atendido conforme definição oficial da fonte | % | maior é melhor |
| `cobertura_esgoto` | percentual atendido conforme definição oficial da fonte | % | maior é melhor |
| `tratamento_esgoto` | percentual tratado quando disponível e comparável | % | maior é melhor |
| `coleta_residuos` | indicador de coleta conforme definição do SNIS | % | maior é melhor |
| `ideb_anos_iniciais` | IDEB divulgado para a etapa | 0–10 | maior é melhor |
| `ideb_anos_finais` | IDEB divulgado para a etapa | 0–10 | maior é melhor |
| `qtd_obitos_agressoes` | óbitos não fetais cuja causa básica está classificada como agressão no SIM | óbitos | menor é melhor |
| `taxa_mortalidade_agressoes_100k` | óbitos por agressão por 100 mil habitantes | por 100 mil hab. | menor é melhor |
| `estabelecimentos_saude_10k` | estabelecimentos cadastrados no CNES por 10 mil habitantes | por 10 mil hab. | maior é melhor, como oferta |
| `cobertura_dados` | proporção de indicadores disponíveis para o município | % | maior é melhor |
| `indice_integracao_areas` | média dos percentis das quatro áreas disponíveis para o município | 0–100 | maior é melhor, comparativo |

### Índice sintético

O painel calcula um índice integrado das quatro áreas para organizar a comparação, mas ele não é um índice oficial de qualidade de vida. A composição atual usa pesos iguais entre saneamento, educação, oferta cadastrada de saúde e segurança por menor taxa de mortes por agressão.

- o cálculo usa percentis municipais, em escala de 0 a 100;
- o município precisa ter pelo menos três dimensões válidas para entrar no cruzamento;
- a cobertura e os anos de referência ficam visíveis na tela;
- o índice não substitui os indicadores originais nem deve ser usado sozinho para decisão pública;
- uma etapa futura deverá testar pesos alternativos e analisar a sensibilidade do ranking.

## 10. Estrutura do painel

### Página única — Brasil em Camadas

A experiência atual concentra a análise em uma única página rolável, sem abas que escondam os dados. A ordem narrativa é:

- filtros de região, UF, porte populacional e indicador;
- KPIs nacionais e cobertura das quatro dimensões;
- quatro cartões com saneamento, educação, saúde e segurança separados;
- mapa e comparação regional do indicador selecionado;
- KPIs cruzados, dispersão educação × saneamento e ranking de equilíbrio;
- rankings de cidades por área, com corte mínimo de população para reduzir distorções;
- tabela de qualidade, fontes, anos de referência e limitações.

O perfil individual de município e a comparação avançada ficam como próxima evolução, depois que a narrativa principal estiver validada.

## 11. Visualização e narrativa

### Princípios

- usar cor para indicar magnitude ou categoria, não para decorar;
- evitar mapas com muitas cores sem legenda clara;
- mostrar o número absoluto junto da porcentagem quando o denominador for relevante;
- usar a mesma escala ao comparar mapas;
- exibir “sem dado” com cor própria, nunca como zero;
- limitar rankings a comparações com cobertura mínima;
- explicar diferenças de ano e metodologia dentro da interface;
- evitar linguagem causal em títulos e textos.

### Narrativa sugerida

1. O Brasil é heterogêneo entre municípios.
2. As dimensões de qualidade de vida não caminham necessariamente juntas.
3. O perfil de um município depende do benchmark escolhido.
4. A ausência de dados também é um resultado importante.
5. A análise ajuda a formular perguntas; não substitui avaliação de políticas públicas.

## 12. Arquitetura técnica recomendada

### Tecnologias utilizadas

- **Python** para ingestão, limpeza e validações;
- **Pandas ou Polars** para transformação;
- **DuckDB** para consultas analíticas locais;
- **Parquet** para dados intermediários e finais;
- **GeoPandas** para validação geográfica;
- **Plotly** para gráficos;
- **Streamlit** para publicação do painel;
- **Git/GitHub** para versionamento e apresentação do projeto.

### Princípio técnico

O painel não depende diretamente de arquivos brutos. O fluxo produz uma tabela final versionada e validada antes da aplicação ser executada.

### Estrutura de repositório sugerida

```text
brasil-em-camadas/
├── README.md
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/              # não versionar arquivos grandes
│   ├── staging/
│   ├── curated/
│   └── marts/
├── docs/
│   ├── dicionario_indicadores.md
│   ├── fontes_e_limitacoes.md
│   └── decisões_metodologicas.md
├── notebooks/
├── src/
│   ├── ingest/
│   ├── transform/
│   ├── quality/
│   └── common/
├── dashboard/
│   ├── app.py
│   └── assets/
└── tests/
```

## 13. Pipeline de dados

```text
1. Descobrir e registrar a fonte
   ↓
2. Baixar o arquivo original e salvar metadados de extração
   ↓
3. Validar formato, encoding, colunas e dicionário
   ↓
4. Padronizar código IBGE, tipos e nomes de campos
   ↓
5. Produzir tabelas limpas por fonte
   ↓
6. Validar duplicidades, cobertura, faixas e denominadores
   ↓
7. Fazer os joins na dimensão municipal
   ↓
8. Calcular indicadores e benchmarks
   ↓
9. Gerar a camada mart para o painel
   ↓
10. Atualizar a aplicação e verificar visualmente
```

## 14. Controles de qualidade

### Chaves e granularidade

- nenhum código municipal nulo na dimensão geográfica;
- códigos com exatamente sete caracteres;
- nenhum município duplicado na dimensão mestre;
- uma linha por chave esperada em cada fato;
- duplicidades tratadas explicitamente quando a fonte estiver no nível de prestador, etapa ou rede.

### Valores

- percentuais entre 0 e 100;
- IDEB dentro do intervalo oficial;
- população não negativa;
- denominador preservado sempre que existir;
- separadores decimais tratados sem conversão silenciosa;
- valores ausentes mantidos como ausentes;
- outliers inspecionados antes de qualquer winsorização ou remoção.

### Integração

- relatório de códigos encontrados em cada fonte;
- relatório de códigos sem correspondência na malha;
- percentual de cobertura por fonte e por indicador;
- validação de que o join não multiplicou linhas;
- amostra manual de municípios conhecidos;
- conferência de totais agregados contra os totais publicados pela fonte.

### Reprodutibilidade

- URL ou caminho oficial de cada arquivo;
- data de download;
- ano de referência;
- hash do arquivo, quando possível;
- versão do código;
- dependências fixadas;
- instrução única para reconstruir os dados.

## 15. Limitações metodológicas

- Os dados não necessariamente são do mesmo ano.
- Cobertura incompleta pode enviesar rankings.
- Indicadores de prestadores não são automaticamente equivalentes a indicadores municipais.
- Diferenças observadas não provam causalidade.
- Municípios muito pequenos podem ter instabilidade em alguns indicadores.
- O IDEB pode não ser publicado para todos os municípios ou etapas.
- Mudanças territoriais e versões de malha podem afetar joins históricos.
- Um índice composto depende de escolhas normativas de pesos e normalização.
- A comparação entre municípios deve considerar porte, região e contexto.

## 16. Escopo atual

### Incluído

- Brasil completo no nível municipal;
- Censo 2022 como base principal;
- malha municipal compatível;
- SNIS para água, esgoto e pelo menos um indicador de resíduos;
- IDEB 2025 para etapas disponíveis;
- uma página analítica única, com rankings e cruzamentos;
- documentação de fontes e indicadores;
- validações automatizadas essenciais;
- publicação do código e instruções de execução.

### Próximas extensões

| Item | Motivo |
|---|---|
| aplicativo mobile nativo | não é necessário para demonstrar a capacidade analítica inicial |
| atualização diária | as fontes são anuais ou possuem ciclos de publicação mais longos |
| previsão de qualidade de vida | exigiria desenho estatístico e validação próprios |
| avaliação causal de políticas | escopo metodológico muito maior |
| índice oficial de desenvolvimento | o projeto não substitui indicadores institucionais |
| módulo completo de saúde | maior complexidade de classificação e integração |
| dados de nível individual | não são necessários e aumentariam riscos de privacidade |

## 17. Roadmap de implementação

### Fase 1 — Contrato de dados

- fechar a lista de variáveis;
- baixar amostras dos arquivos;
- registrar dicionários e definições;
- confirmar anos e granularidades;
- criar o catálogo de indicadores.

### Fase 2 — Ingestão e limpeza

- implementar download ou leitura parametrizada;
- criar camadas `raw`, `staging` e `curated`;
- padronizar chaves e tipos;
- produzir relatórios de qualidade.

### Fase 3 — Integração e métricas

- construir `dim_municipio`;
- integrar Censo, SNIS, Inep, CNES e Sinesp;
- calcular benchmarks;
- validar joins e cobertura;
- gerar `fct_indicadores_municipio`.

### Fase 4 — Painel analítico

- implementar filtros globais;
- construir mapa e perfil municipal;
- adicionar comparação e gaps;
- incluir tooltips metodológicos;
- revisar acessibilidade e responsividade.

### Fase 5 — Publicação e portfólio

- escrever README orientado a recrutadores;
- adicionar screenshots e GIF curto;
- publicar o painel;
- publicar código e documentação;
- registrar limitações e próximos passos.

## 18. Critérios de conclusão

- [ ] As fontes oficiais e os arquivos exatos estão registrados.
- [ ] Cada indicador possui definição, fórmula, unidade, ano e fonte.
- [ ] A integração usa código IBGE, não nome do município.
- [ ] Os joins não produzem duplicidade na tabela final.
- [ ] A cobertura e os valores ausentes são exibidos.
- [ ] O painel possui mapa, rankings, cruzamentos e qualidade dos dados.
- [ ] A aplicação executa a partir de instruções documentadas.
- [ ] O pipeline pode ser reproduzido sem editar manualmente arquivos intermediários.
- [ ] O README explica o problema, as escolhas e as limitações.
- [ ] A interface foi revisada com dados reais e exemplos de municípios.

## 19. Próximas extensões

Ampliar os adaptadores e dicionários técnicos das fontes e selecionar novas variáveis para o painel. A próxima entrega deve conter:

1. código e nome do município;
2. UF e região;
3. população;
4. uma medida de rendimento;
5. uma medida domiciliar ou urbanística;
6. um indicador de água;
7. um indicador de esgoto;
8. IDEB por etapa, quando disponível.
9. estabelecimentos de saúde por município;
10. registros e taxa descritiva de segurança por indicador.

Isso permite validar a integração completa com baixo risco antes de adicionar dezenas de colunas ou um índice composto.

## 20. Fontes consultadas

- [IBGE — Censo Demográfico 2022](https://www.ibge.gov.br/estatisticas/sociais/trabalho/22827-censo-demografico-2022.html?edicao=41852&t=resultados)
- [IBGE — API SIDRA](https://apisidra.ibge.gov.br/)
- [IBGE — Malhas territoriais](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html?edicao=36516&t=acesso-ao-produto)
- [Ministério das Cidades — SNIS](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis)
- [Inep — Resultados do IDEB](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados)
- [Inep — Microdados do Censo Escolar](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar)
- [Ministério da Saúde — CNES](https://dadosabertos.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude)
- [Ministério da Saúde — SIM](https://dadosabertos.saude.gov.br/dataset/sim)
- [DATASUS — TABNET](https://datasus.saude.gov.br/informacoes-de-saude-tabnet/)
- [MJSP — Dados Nacionais de Segurança Pública](https://dados.mj.gov.br/dataset/sistema-nacional-de-estatisticas-de-seguranca-publica)
- [MJSP — VDE](https://www.gov.br/mj/pt-br/assuntos/sua-seguranca/seguranca-publica/diretoria-de-gestao-e-integracao-de-informacoes-1/produtos/vde/)

---

**Decisão registrada:** o painel é construído com Streamlit/Plotly. O pipeline permanece independente da ferramenta de visualização.
