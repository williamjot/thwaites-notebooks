# Histórico e publicações

## Publicação no Read the Docs (igual ao `icepyx`)

Este repositório já inclui `.readthedocs.yaml` e `docs/requirements.txt` prontos para publicação gratuita no [Read the Docs](https://readthedocs.org/):

1. Publique a pasta `NOTEBOOK` como repositório no GitHub.
2. No painel do Read the Docs, clique em **Import a Project** e selecione o repositório.
3. O Read the Docs detecta automaticamente `.readthedocs.yaml`, instala `docs/requirements.txt` e publica o site em `https://<nome-do-projeto>.readthedocs.io/`.

## Publicação alternativa no GitHub Pages

O workflow `.github/workflows/docs.yml` permite publicar o mesmo site automaticamente em `https://<usuario>.github.io/<repositorio>/` bastando ativar **Settings → Pages → Source: GitHub Actions**.

## Linha do tempo

- **2026.1 (Dezembro 2026):** estruturação inicial do portal Sphinx + `sphinx_rtd_theme` + `myst-nb`, integrando os 10 cadernos didáticos (`00`–`09`) e os 4 cadernos de estudo (Física/Matemática e Estatística com soluções) do repositório `thwaites-dynamic-thinning`.

- **2026.2 (Dezembro 2026):** seção **Derretimento basal**, lida de `thwaites-basal-melt-icesat2` a cada build: cadernos 00–07, trilha de estudo e soluções, um caderno de leitura por script e por módulo da biblioteca, fluxo das etapas (do `Snakefile`) e mapa das etapas. O site passa a ser refeito também uma vez por dia e quando aquele repositório avisa que mudou. O antigo site próprio do derretimento basal redireciona para cá.

- **2026.3 (Dezembro 2026):** as seções "Simulação com dados reais do projeto" dos cadernos 01–09 do afinamento dinâmico e o caderno 10 passam a morar no `thwaites-dynamic-thinning`, executados lá com saídas gravadas, e chegam aqui pela sincronização. Cada seção agora recalcula um valor oficial a partir das partes de uma tabela real e o confere. Os cadernos 01–09 voltam a ter o resumo, as limitações e os exercícios, que a edição feita só no portal tinha substituído.

- **2026.4 (Dezembro 2026):** as duas seções passam a ter a mesma estrutura, nas mesmas pastas
  (`afinamento_dinamico/` e `derretimento_basal/`, cada uma com `cadernos/`, `estudo/`,
  `cadeia_scripts/` e `referencia/`), e os cadernos de leitura dos scripts das duas saem do mesmo
  gerador (`portal/cadeia.py`), sem caminho fixo de máquina e conferidos por teste contra o código
  de origem. A cadeia do afinamento dinâmico ganha a biblioteca `thwaites_dyn`. O derretimento basal
  passa a ter os cadernos 00–11. Os endereços antigos (`example_notebooks/`, `estudo/`,
  `cadeia_scripts/`, `reference/`, `derretimento_basal/codigo/`) redirecionam para os novos.
