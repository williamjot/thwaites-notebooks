# Derretimento basal perto da linha de aterramento

Esta seção traz os cadernos, o código e o mapa das etapas do repositório {{ basal_repo }}: uma
estimativa, com o ICESat-2, do derretimento na base do gelo flutuante perto da linha de aterramento
da Geleira Thwaites, de 2019 a 2026. A estimativa cobre o tronco principal e a Thwaites Eastern Ice
Shelf (TEIS) até 20 km a jusante da linha de aterramento, só em gelo ainda coerente (não mélange).

```{admonition} De onde vem esta seção
:class: note
Nada aqui é escrito no portal. A cada build, os cadernos, o código e o mapa das etapas são lidos de
{{ basal_origem }}. Para corrigir um caderno ou um script, corrija-o naquele repositório.
```

## Método em uma equação

O derretimento é calculado em referencial lagrangiano. O bordo livre do ATL06 vira espessura
hidrostática, as parcelas de gelo são advectadas com a velocidade do ITS_LIVE, e a variação de
espessura ao longo de cada parcela é combinada com a divergência do fluxo e o balanço de massa de
superfície:

$$
m = \frac{\mathrm{SMB}}{\rho_i} - \frac{DH}{Dt} - H\,\nabla\!\cdot\!\mathbf{v}
$$

Uma caixa de fluxo euleriana no tronco (etapa L13) serve de controle independente. Todo teste foi
escrito no pré-registro (`docs/PRE_REGISTRO.md`) antes de ser rodado, e teste que falhou aparece
como falho.

## Onde estão os números

Os resultados **não são repetidos neste site**. Eles vivem nas tabelas versionadas em
`outputs/tables/` e no
[resumo do README](https://github.com/williamjot/thwaites-basal-melt-icesat2#resultados-em-resumo),
onde um teste confere cada número citado contra a tabela de origem. Os cadernos ensinam o método
com dados sintéticos e terminam lendo essas tabelas.

## Relação com o afinamento dinâmico

O repositório do derretimento basal lê **dados** do `thwaites-dynamic-thinning`: extratos ATL06,
polígonos MEaSUREs, firn e SMB, a geometria da caixa de fluxo e, só na caixa de fluxo (L13), o campo
de dh/dt de 1 km, usado para atualizar a espessura nas células que não flutuam. A cadeia lagrangiana
não usa esse campo. O código que vinha de lá (a reprodução do método de Meng et al. 2025 e a caixa de fluxo)
está copiado no pacote `derretimento_basal`, com o corpo das funções conferido por hash. Detalhes em
[Arquitetura](arquitetura.md).

## Conteúdo

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Cadernos 00–07
:link: cadernos/README
:link-type: doc
Flutuação, espessura hidrostática, máscara de gelo coerente, conservação de massa, advecção,
divergência, jackknife e caixa de fluxo, com dados sintéticos e as tabelas reais.
:::

:::{grid-item-card} Trilha de estudo
:link: cadernos/estudo/README
:link-type: doc
Exercícios de física, matemática e estatística, com conferência automática e soluções.
:::

:::{grid-item-card} Scripts e biblioteca
:link: codigo/index
:link-type: doc
Cada script da cadeia e cada módulo de `derretimento_basal` como caderno de leitura, por função.
:::

:::{grid-item-card} Fluxo e mapa das etapas
:link: fluxo_etapas
:link-type: doc
A ordem do `Snakefile`, os identificadores L02…L13 do pré-registro e as entradas e saídas de cada etapa.
:::
::::

## Limitações a ter em mente

- **Zona de flexão.** A espessura hidrostática não vale perto da linha de aterramento; as faixas mais
  próximas dependem de uma correção (L03b) calibrada com radar.
- **Último período.** Os valores de 2024 em diante são condicionais: a velocidade vem só do ITS_LIVE,
  o conteúdo de ar do firn fica constante depois de 2025, e janelas mais curtas mudam o valor do tronco.
- **Faixa 0–1 km do tronco.** Oscila entre períodos e fica na zona de flexão; não é interpretada.
- **Advecção.** Uma velocidade errada desloca as parcelas e enviesa o ajuste da variação de espessura.
- **Dados de figura.** Alguns CSV de `outputs/figures/dados/` vêm de uma sessão interativa anterior,
  sem script que os grave.

A lista completa está em "Limitações conhecidas" no README do repositório.
