# Afinamento dinâmico e balanço de massa

Esta seção traz os cadernos, a trilha de estudo e o código do repositório
[`thwaites-dynamic-thinning`](https://github.com/williamjot/thwaites-dynamic-thinning): a perda de
massa do gelo aterrado da Geleira Thwaites de 2018 a 2026, quanto dela tem origem dinâmica e se o
afinamento se intensificou em relação a 2003–2009.

```{admonition} De onde vem esta seção
:class: note
Os cadernos e o código são copiados daquele repositório por `sincronizar_notebooks.py` e
versionados aqui (o repositório de origem é privado). Para corrigir um caderno ou um script,
corrija-o lá e sincronize; uma edição feita só aqui é apagada na próxima sincronização.
```

## Método em três fechamentos

O balanço de massa do gelo aterrado é fechado por três métodos independentes:

1. **Altimetria laser** (ICESat-2 ATL06 r007): séries por ponto de referência, interpolação por
   krigagem com deriva externa e conversão de volume em massa com o conteúdo de ar do firn e o
   ajuste isostático glacial;
2. **Gravimetria** (GRACE-FO): integração em *mascons*, com correção de vazamento de sinal;
3. **Entrada e saída**: balanço de massa de superfície a montante de uma porta perto da linha de
   aterramento menos a descarga de gelo através dela.

O afinamento de 2003–2009 (ICESat/GLAS) e o de 2018–2026 (ICESat-2) são comparados por um modelo
de efeitos fixos. O contexto e as perguntas estão em [Origem e propósito](../getting_started/origem_proposito.md).

## Onde estão os números

Os resultados vivem nas tabelas versionadas em `outputs/tables/` daquele repositório. Os cadernos
ensinam o método com dados sintéticos e terminam lendo essas tabelas.

## Conteúdo

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Cadernos
:link: cadernos/index
:link-type: doc
Do controle de qualidade do ATL06 ao fechamento de massa e à reprodução completa do projeto.
:::

:::{grid-item-card} Trilha de estudo
:link: estudo/index
:link-type: doc
Exercícios de física, matemática e estatística, com conferência automática e soluções.
:::

:::{grid-item-card} Cadeia de scripts
:link: cadeia_scripts/index
:link-type: doc
Cada script da cadeia e cada módulo de `thwaites_dyn` como caderno de leitura, por função.
:::

:::{grid-item-card} Referência
:link: referencia/arquitetura
:link-type: doc
Arquitetura do repositório, correspondência entre cadernos e etapas, e constantes.
:::
::::
