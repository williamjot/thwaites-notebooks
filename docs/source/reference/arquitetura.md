# Arquitetura e fluxo de dados

A cadeia computacional principal vive em `thwaites-dynamic-thinning` e segue separação estrita entre biblioteca reutilizável, scripts de orquestração, parâmetros declarativos e resultados versionados:

| Pasta | Papel |
|---|---|
| `src/thwaites_dyn/` | Biblioteca Python (`geometria`, `altimetria`, `interpolacao`, `massa`, `caminhos`, `constantes`, `config`) |
| `scripts/` | Etapas principais (`aquisicao/`, `altimetria/`, `balanco_massa/`, `adelgacamento/`) |
| `analises/` | Análises derivadas (`sensibilidade_massa/`, `lagos_subglaciais/`) |
| `config/` | Parâmetros em YAML, uma seção por script |
| `outputs/tables/` | Tabelas versionadas (CSV/JSON) que sustentam todos os números do manuscrito e da metodologia |
| `figuras/` | Exportação de dados em Python (`dados/`) e geração de figuras em R (`artigo/`, `exploratorias/`) |
| `tests/` | Testes automatizados `pytest` (física, organização, tabelas derivadas, integridade documental e ablações) |
| `Snakefile` | Orquestração reprodutível de dependências (`artigo`, `figuras`, `analises`, `tudo`) |

## Correspondência entre cadernos e etapas da cadeia

| Caderno | Tema principal | Módulos / scripts correspondentes |
|---|---|---|
| `00` | Introdução, bacia e ICESat-2 | `thwaites_dyn.geometria.dominio` |
| `01` | Controle de qualidade do ATL06 | `escolher_qc_por_erro.py`, `inventariar_flags_atl06.py` |
| `02` | Pontos de referência (repetição de trilha) | `repeat_track.py`, `calcular_pontos_referencia.py` |
| `03` | Séries temporais por ponto (IRLS-L1 + MAD) | `serie_ponto.py`, `ajustar_series_pontos.py` |
| `04` | Interpolação geoestatística (KED) e CV | `interp.py`, `interpolar_campo_dhdt.py` |
| `05` | Conversão altura → massa, firn e GIA | `firn_gia.py`, `calcular_massa_altimetria.py` |
| `06` | Método de entrada e saída (IOM) | `entrada_saida.py`, `calcular_entrada_saida.py` |
| `07` | Gravimetria GRACE-FO e fechamento | `grace.py`, `processar_grace.py`, `fechar_balanco.py` |
| `08` | ICESat vs. ICESat-2 (efeitos fixos) | `glas.py`, `ajustar_efeitos_fixos_glas.py` |
| `09` | Linhas de fluxo (RK2) e série multimissão | `tracar_perfis_fluxo.py`, `validar_serie_itslive.py` |
