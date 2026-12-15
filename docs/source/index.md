# Geleira Thwaites — Cadernos e Documentação ICESat-2

Cadernos (*Jupyter Notebooks*) e documentação do projeto **THWAITES-PROJECT**, sobre a Geleira
Thwaites, na Antártica Ocidental. O portal reúne dois repositórios, e cada um tem uma seção com as
mesmas quatro partes:

| Parte | O que tem |
|---|---|
| **Cadernos** | o método explicado passo a passo, com dados sintéticos, terminando nas tabelas reais |
| **Estudo** | exercícios de física, matemática e estatística, com conferência automática e soluções |
| **Cadeia de scripts** | cada script e cada módulo da biblioteca como caderno de leitura, uma célula por função |
| **Referência** | arquitetura do repositório, etapas e constantes |

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Afinamento dinâmico e balanço de massa (2003–2026)
:link: afinamento_dinamico/index
:link-type: doc
`thwaites-dynamic-thinning`: perda de massa do gelo aterrado por altimetria (ICESat-2 e
ICESat/GLAS), gravimetria (GRACE-FO) e entrada–saída, e quanto dela é dinâmica.
:::

:::{grid-item-card} Derretimento basal perto da linha de aterramento (2019–2026)
:link: derretimento_basal/index
:link-type: doc
`thwaites-basal-melt-icesat2`: derretimento lagrangiano do gelo flutuante com o ICESat-2, com
uma caixa de fluxo euleriana como controle independente.
:::

:::{grid-item-card} Primeiros passos
:link: getting_started/origem_proposito
:link-type: doc
Contexto científico, instalação do ambiente local e citação.
:::

:::{grid-item-card} Sobre o projeto
:link: about/repositorios
:link-type: doc
Os repositórios do projeto, como contribuir e o histórico do portal.
:::
::::

```{toctree}
:maxdepth: 1
:caption: Primeiros passos

getting_started/origem_proposito
getting_started/instalacao
getting_started/citacao
```

```{toctree}
:maxdepth: 1
:caption: Afinamento dinâmico

afinamento_dinamico/index
afinamento_dinamico/cadernos/index
afinamento_dinamico/estudo/index
afinamento_dinamico/cadeia_scripts/index
afinamento_dinamico/referencia/arquitetura
afinamento_dinamico/referencia/constantes
```

```{toctree}
:maxdepth: 1
:caption: Derretimento basal

derretimento_basal/index
derretimento_basal/cadernos/index
derretimento_basal/estudo/index
derretimento_basal/cadeia_scripts/index
derretimento_basal/referencia/arquitetura
derretimento_basal/referencia/fluxo_etapas
derretimento_basal/referencia/mapa_etapas
```

```{toctree}
:maxdepth: 1
:caption: Sobre o projeto

about/repositorios
about/contribuicao
about/historico
```
