# Geleira Thwaites — Cadernos e Documentação ICESat-2

Bem-vindo à documentação interativa em estilo **Read the Docs** dos cadernos (*Jupyter Notebooks*) do projeto **THWAITES-PROJECT**. O portal reúne dois repositórios:

- **Afinamento dinâmico e balanço de massa do gelo aterrado, 2003–2026** (`thwaites-dynamic-thinning`): a trilha didática do processamento de altimetria laser orbital (**ICESat-2 ATL06 r007** e **ICESat/GLAS GLAH12 r34**), interpolação geoestatística (**KED**), fechamento de massa multimétodo (**altimetria**, **GRACE-FO** e **entrada–saída**) e exercícios de física, matemática e estatística;
- **Derretimento basal perto da linha de aterramento, 2019–2026** (`thwaites-basal-melt-icesat2`): derretimento lagrangiano do gelo flutuante com o ICESat-2, com uma caixa de fluxo euleriana como controle independente.

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Primeiros passos
:link: getting_started/origem_proposito
:link-type: doc
Entenda o contexto científico da Geleira Thwaites, como configurar o ambiente local e como citar este trabalho.
:::

:::{grid-item-card} Cadernos passo a passo (00–10)
:link: example_notebooks/00_introducao_thwaites_icesat2
:link-type: doc
Onze notebooks interativos cobrindo do controle de qualidade do ATL06 ao fechamento de massa, simulação com dados reais e reprodução completa do projeto.
:::

:::{grid-item-card} Cadernos de estudo e exercícios
:link: estudo/01_fisica_e_matematica
:link-type: doc
Fundamentação prática e listas resolvidas de física glaciológica, matemática aplicada e estatística robusta do balanço de massa.
:::

:::{grid-item-card} Cadernos da cadeia (45 scripts)
:link: cadeia_scripts/index
:link-type: doc
Todos os 45 scripts Python da cadeia (`scripts/`, `analises/`, `figuras/dados/`) convertidos em `.ipynb` editáveis por função.
:::

:::{grid-item-card} Referência técnica
:link: reference/arquitetura
:link-type: doc
Mapa da cadeia `dado → script → tabela → figura`, constantes físicas compartilhadas (`thwaites_dyn`) e ecossistema dos repositórios.
:::

:::{grid-item-card} Derretimento basal
:link: derretimento_basal/index
:link-type: doc
Cadernos 00–07, trilha de estudo, scripts e biblioteca, fluxo e mapa das etapas do `thwaites-basal-melt-icesat2`, lidos do repositório a cada build.
:::
::::

```{toctree}
:maxdepth: 2
:caption: Primeiros passos

getting_started/origem_proposito
getting_started/instalacao
getting_started/citacao
```

```{toctree}
:maxdepth: 2
:caption: Afinamento dinâmico: cadernos (00–10)

example_notebooks/00_introducao_thwaites_icesat2
example_notebooks/01_atl06_controle_qualidade
example_notebooks/02_repeticao_de_trilha
example_notebooks/03_serie_temporal_por_ponto
example_notebooks/04_interpolacao_validacao_cruzada
example_notebooks/05_altura_para_massa_incerteza
example_notebooks/06_balanco_entrada_saida
example_notebooks/07_gravimetria_grace_fechamento
example_notebooks/08_icesat_vs_icesat2_efeitos_fixos
example_notebooks/09_linhas_de_fluxo_registro_multimissao
example_notebooks/10_reproducao_completa_do_projeto
```

```{toctree}
:maxdepth: 2
:caption: Afinamento dinâmico: estudo

estudo/01_fisica_e_matematica
estudo/02_estatistica
estudo/solucoes/01_fisica_e_matematica
estudo/solucoes/02_estatistica
```

```{toctree}
:maxdepth: 2
:caption: Afinamento dinâmico: scripts (45)

cadeia_scripts/index
```

```{toctree}
:maxdepth: 2
:caption: Derretimento basal

derretimento_basal/index
derretimento_basal/cadernos/README
derretimento_basal/codigo/index
derretimento_basal/fluxo_etapas
derretimento_basal/mapa_etapas
derretimento_basal/arquitetura
```

```{toctree}
:maxdepth: 2
:caption: Referência técnica

reference/arquitetura
reference/constantes
reference/repositorios
```

```{toctree}
:maxdepth: 2
:caption: Sobre o projeto

about/contribuicao
about/historico
```
