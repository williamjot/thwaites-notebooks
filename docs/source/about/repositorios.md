# Ecossistema THWAITES-PROJECT

O projeto organiza o estudo do sistema da Geleira Thwaites em repositórios complementares sob a pasta-mãe `THWAITES-PROJECT/`:

- **`thwaites-dynamic-thinning`:** afinamento dinâmico e balanço de massa do gelo aterrado (2003–2026) por altimetria, GRACE-FO e entrada–saída; produz o campo contínuo de $\mathrm{d}h/\mathrm{d}t$ em 1 km.
- **`thwaites-basal-melt-icesat2`:** derretimento basal lagrangiano do gelo flutuante perto da linha de aterramento (tronco e TEIS, 2019–2026) a partir do ICESat-2. Lê do `thwaites-dynamic-thinning` dados (extratos ATL06, MEaSUREs, firn, SMB, geometria da caixa de fluxo) e, só na caixa de fluxo, o campo de $\mathrm{d}h/\mathrm{d}t$ de 1 km; o código que usava de lá está copiado no pacote `derretimento_basal`. Seção [Derretimento basal](../derretimento_basal/index.md) deste portal.
- **`thwaites-melange-crevasses`:** dinâmica da mélange de gelo e fendas na margem frontal.
- **`thwaites-notebooks` (este site):** portal unificado de documentação e cadernos interativos em Sphinx + Read the Docs + MyST-NB. A seção do derretimento basal é lida do próprio repositório a cada build (ver [Arquitetura do derretimento basal](../derretimento_basal/referencia/arquitetura.md)).
