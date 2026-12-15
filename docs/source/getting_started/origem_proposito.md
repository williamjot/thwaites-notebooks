# Origem e propósito

## Pergunta científica

O sistema da **Geleira Thwaites** (Mar de Amundsen, Antártica Ocidental) é uma das maiores fontes potenciais de elevação do nível médio global do mar devido à sua geometria de leito retrógrado e vulnerabilidade à instabilidade de manto de gelo marinho (*Marine Ice Sheet Instability*, MISI).

Este conjunto de cadernos documenta, de forma transparente e reproduzível, a metodologia empregada no trabalho de conclusão de curso (Instituto de Geociências, Universidade de Brasília) e no manuscrito associado para responder:

> *Qual é a taxa de perda de massa do gelo aterrado da Geleira Thwaites entre 2018 e 2026, quanto dela tem origem dinâmica e se essa taxa se intensificou em relação a 2003–2009?*

## Fechamento por três métodos independentes

Para garantir robustez física e diagnosticar incertezas sistemáticas, o balanço de massa do gelo aterrado é fechado por três abordagens complementares:

1. **Altimetria laser orbital (ICESat-2 ATL06 r007):** séries por ponto de referência, interpolação por krigagem com deriva externa (KED em $\log v$), conversão volume–massa descontando conteúdo de ar no firn (GEMB) e ajuste isostático glacial (GIA regional de Willen et al., 2025).
2. **Gravimetria espacial (GRACE-FO JPL RL06.3 CRI):** integração esférica em *mascons* com correção de vazamento por modelagem direta ($k$) e controle regional independente sobre 8 *mascons*.
3. **Método de entrada e saída (IOM):** diferença entre balanço de massa superficial (SMB) a montante de um portão recuado a 10 km da linha de aterramento e descarga sólida através do portão (espessura BedMachine v4.1 atualizada com $\mathrm{d}h/\mathrm{d}t$ e velocidade ITS_LIVE v2 calibrada com Sentinel-1).

A evolução histórica do afinamento dinâmico (2003–2009 vs. 2018–2026) é avaliada via **modelo de efeitos fixos** (IRLS de Huber + bootstrap em dois níveis) combinando **ICESat/GLAS (GLAH12 r34)** e **ICESat-2**, contextualizada temporalmente de 1994 a 2020 pelo registro multimissão **ITS_LIVE (NSIDC-0782)**.

## Derretimento basal perto da linha de aterramento

A seção [Derretimento basal](../derretimento_basal/index.md) trata de outra pergunta, no mesmo sistema: quanto gelo derrete por baixo da parte flutuante da Thwaites, no tronco principal e na Thwaites Eastern Ice Shelf, até 20 km a jusante da linha de aterramento, de 2019 a 2026. O derretimento é estimado em referencial lagrangiano a partir da espessura hidrostática do ICESat-2 e conferido por uma caixa de fluxo euleriana independente; todo teste foi pré-registrado antes de rodar.
