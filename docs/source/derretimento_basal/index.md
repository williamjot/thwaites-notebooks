# Derretimento basal perto da linha de aterramento

Esta seção traz os cadernos, a trilha de estudo e o código do repositório {{ basal_repo }}: uma
estimativa, com o ICESat-2, do derretimento na base do gelo flutuante perto da linha de aterramento
da Geleira Thwaites, de 2019 a 2026. A estimativa cobre o tronco principal e a Thwaites Eastern Ice
Shelf (TEIS) até 20 km a jusante da linha de aterramento, só em gelo ainda coerente (não mélange).

```{admonition} De onde vem esta seção
:class: note
Nada aqui é escrito no portal. A cada build, os cadernos, o código e o fluxo das etapas são lidos de
{{ basal_origem }}. Para corrigir um caderno ou um script, corrija-o naquele repositório.
```

## Método em uma equação

O derretimento é calculado em referencial lagrangiano, como em trabalhos anteriores com altimetria
sobre plataformas de gelo (Dutrieux et al., 2013; Moholdt et al., 2014; Shean et al., 2019). O bordo livre do ATL06 vira espessura
hidrostática, as parcelas de gelo são advectadas com a velocidade do ITS_LIVE, e a variação de
espessura ao longo de cada parcela é combinada com a divergência do fluxo e o balanço de massa de
superfície:

$$
m = \frac{\mathrm{SMB}}{\rho_i} - \frac{DH}{Dt} - H\,\nabla\!\cdot\!\mathbf{v}
$$

Uma caixa de fluxo euleriana no tronco (etapa `dividir_caixa_fluxo`) serve de controle
independente. Cada escolha do método e a evidência que a sustenta estão em `docs/ESCOLHAS.md`, e
teste que falhou aparece como falho.

## Onde estão os números

Os resultados **não são repetidos neste site**. Eles vivem nas tabelas versionadas em
`outputs/tables/` e no
[resumo do README](https://github.com/williamjot/thwaites-basal-melt-icesat2#resultados-em-resumo),
onde um teste confere cada número citado contra a tabela de origem. Os cadernos ensinam o método
com dados sintéticos e terminam lendo essas tabelas.

## Relação com o afinamento dinâmico

O repositório do derretimento basal lê **dados** do `thwaites-dynamic-thinning`: extratos ATL06,
polígonos MEaSUREs, firn e SMB, a geometria da caixa de fluxo e, só na caixa de fluxo, o campo de
dh/dt de 1 km, usado para atualizar a espessura nas células que não flutuam. A cadeia lagrangiana
não usa esse campo. O código que vem de lá (o núcleo lagrangiano e a caixa
de fluxo) está copiado no pacote `derretimento_basal`, com o corpo das funções conferido por hash.
Detalhes em [Arquitetura](referencia/arquitetura.md).

## Conteúdo

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Cadernos
:link: cadernos/index
:link-type: doc
Flutuação, espessura hidrostática, máscara de gelo coerente, conservação de massa, advecção,
divergência, jackknife, caixa de fluxo, linha composta, curva m(d) e derretimento por período.
:::

:::{grid-item-card} Trilha de estudo
:link: estudo/index
:link-type: doc
Exercícios de física, matemática e estatística, com conferência automática e soluções.
:::

:::{grid-item-card} Cadeia de scripts
:link: cadeia_scripts/index
:link-type: doc
Cada script da cadeia e cada módulo de `derretimento_basal` como caderno de leitura, por função.
:::

:::{grid-item-card} Referência
:link: referencia/arquitetura
:link-type: doc
Arquitetura do repositório e fluxo das etapas do `Snakefile`.
:::
::::

## Limitações a ter em mente

- **Zona de flexão.** A espessura hidrostática não vale perto da linha de aterramento; as faixas mais
  próximas dependem de uma correção calibrada com radar (`avaliar_erro_hidrostatico_coerente`).
- **Último período.** Os valores de 2024 em diante são condicionais: a velocidade vem só do ITS_LIVE,
  o conteúdo de ar do firn fica constante depois de 2025, e janelas mais curtas mudam o valor do tronco.
- **Faixa 0–1 km do tronco.** Oscila entre períodos e fica na zona de flexão; não é interpretada.
- **Advecção.** Uma velocidade errada desloca as parcelas e enviesa o ajuste da variação de espessura.
- **Dados de figura.** Alguns CSV de `outputs/figures/dados/` vêm de uma sessão interativa,
  sem script que os grave.

A lista completa está em "Limitações conhecidas" no README do repositório.
