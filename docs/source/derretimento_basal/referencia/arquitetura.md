# Arquitetura do derretimento basal

O repositório {{ basal_repo }} segue a mesma organização do `thwaites-dynamic-thinning`: biblioteca
reutilizável, scripts que só orquestram, parâmetros declarados em YAML, ordem de execução no
`Snakefile` e resultados versionados.

## Pastas

| Pasta | Papel |
|---|---|
| `src/derretimento_basal/` | Biblioteca (`pip install -e .`): `caminhos`, `config`, `constantes`, `geometria/`, `espessura/`, `forcantes/`, `derretimento/`, e o código copiado do irmão (`metodo_meng2025`, `caixa_aterramento`, `massa_*`) |
| `scripts/` | Cadeia principal: `preparo/`, `erro_hidrostatico/`, `derretimento/` |
| `analises/verificacao_independente/` | Os dois controles independentes: métodos alternativos (`comparar_metodos_derretimento`) e sub-caixas da caixa de fluxo (`dividir_caixa_fluxo`) |
| `config/` | Parâmetros em YAML, um arquivo por pasta de scripts, uma seção por script |
| `figuras/` | Dados das figuras em Python (`dados/`), figuras do artigo em R (`artigo/`) e do relatório (`relatorio/`) |
| `outputs/` | `tables/` (resultados versionados) e `figures/` |
| `notebooks/` | Cadernos 00–11 e a trilha de estudo (a fonte das páginas [Cadernos](../cadernos/index.md) e [Trilha de estudo](../estudo/index.md)) |
| `docs/` | Pré-registro, registro de decisões, mapa das etapas, métodos e relatório |
| `tests/` | Organização, integridade número × tabela e cópias do irmão (`pytest`) |
| `Snakefile` | Ordem e dependências das etapas (alvos `cadeia`, `analises`, `figuras`, `tudo`) |

## Regras

- **Script = orquestração.** Nenhum script importa outro; o código usado por mais de uma etapa fica
  na biblioteca.
- **Nome = verbo no infinitivo + objeto, sem número.** A ordem está no `Snakefile`; o identificador do
  pré-registro (L02…L13) fica num comentário de cada etapa e no [mapa das etapas](mapa_etapas.md).
- **Parâmetros em `config/<pasta>.yaml`**, lidos com `config.parametros("<pasta>", "<script>")`.
- **Cabeçalho.** Cada script começa com um docstring: método, entradas, saídas, critérios e uso. É
  esse docstring que abre cada caderno da [Cadeia de scripts](../cadeia_scripts/index.md).

## Constantes

Em `derretimento_basal.constantes`:

| Constante | Símbolo | Valor | Unidade |
|---|---|---|---|
| Densidade do gelo (`RHO_I`) | $\rho_i$ | $917$ | $\mathrm{kg\,m^{-3}}$ |
| Densidade da água do mar (`RHO_W`) | $\rho_w$ | $1028$ | $\mathrm{kg\,m^{-3}}$ |
| Bordo livre → espessura (`K`) | $K = \rho_w/(\rho_w-\rho_i)$ | $9{,}261$ | adimensional |
| Topografia dinâmica média (`MDT`) | — | $-1{,}65$ | m |

A caixa de fluxo copiada do irmão usa $\rho_w = 1027\ \mathrm{kg\,m^{-3}}$ no próprio módulo (exceção
registrada no repositório). A caixa da língua e a grade de 1 km estão em
`derretimento_basal.geometria.dominio`, em EPSG:3031.

## O que vem do thwaites-dynamic-thinning

- **Dados**, pela pasta `project_dir` de `config/caminhos.yaml`: extratos ATL06 r007, polígonos
  MEaSUREs, firn (IMAU-FDM, GEMB), SMB (RACMO, GEMB), a geometria da caixa de fluxo (BedMachine) e,
  só na caixa de fluxo (`dividir_caixa_fluxo`), o campo de dh/dt de 1 km (`data/grade/dhdt_1000m.nc`), que atualiza a
  espessura nas células que não flutuam. A cadeia lagrangiana não usa esse campo.
- **Código copiado**, não importado: `metodo_meng2025.py`, `caixa_aterramento.py`, `massa_firn_gia.py`
  e `massa_entrada_saida.py`, com o corpo das funções igual ao do commit de origem (hash da árvore
  sintática conferido por `tests/test_copias_irmao.py`).

Os dois repositórios **não** usam os mesmos insumos de velocidade e de firn; a tabela das diferenças
está no README do derretimento basal ("Insumos e diferenças em relação ao thwaites-dynamic-thinning").

## Como esta seção é montada

```text
thwaites-basal-melt-icesat2                      thwaites-notebooks (este portal)
  notebooks/[0-9][0-9]_*.ipynb, README.md ── cópia ──▶  derretimento_basal/cadernos/
  notebooks/estudo/ (com solucoes/)      ── cópia ──▶  derretimento_basal/estudo/
  scripts/, analises/, figuras/          ── vista ──▶  derretimento_basal/cadeia_scripts/<categoria>/
  src/derretimento_basal/                ── vista ──▶  derretimento_basal/cadeia_scripts/biblioteca/
  docs/MAPA_ETAPAS.md                    ── cópia ──▶  derretimento_basal/referencia/mapa_etapas.md
  Snakefile (ETAPAS)                     ── tabela ─▶  derretimento_basal/referencia/fluxo_etapas.md
```

- Quem faz: `portal/derretimento_basal.py`, chamado por `docs/source/conf.py` no início do build. Os
  cadernos da cadeia saem de `portal/cadeia.py`, o mesmo gerador da seção do afinamento dinâmico:
  as duas seções têm as mesmas partes, nas mesmas pastas.
- Origem deste build: {{ basal_origem }}.
- As páginas geradas estão no `.gitignore` do portal e são refeitas a cada build; só esta página e a
  [visão geral](../index.md) são escritas à mão.
- Os cadernos vão byte a byte, com as saídas gravadas: o site não os executa.
- Os cadernos de código são vistas de leitura: `tests/test_portal.py` confere que o código de cada
  um tem a mesma árvore sintática do arquivo de origem.
- O site publicado é refeito a cada push no portal, uma vez por dia e quando o repositório do
  derretimento basal avisa que mudou.
