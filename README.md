# THWAITES-PROJECT — Site de Cadernos (Read the Docs / Sphinx)

Base completa de documentação científica e cadernos interativos (*Jupyter Notebooks*) no mesmo formato de `icepyx.readthedocs.io`: **Sphinx** + **`sphinx_rtd_theme`** + **`myst-nb`** + **`sphinx-design`** + **`sphinx-copybutton`** + **MathJax**.

Reúne dois repositórios:

- **Afinamento dinâmico** (`thwaites-dynamic-thinning`): cadernos e scripts copiados para cá por `sincronizar_notebooks.py` e `gerar_notebooks_scripts.py` e versionados neste repositório;
- **Derretimento basal** (`thwaites-basal-melt-icesat2`): **nada é versionado aqui**. A cada build, `docs/source/conf.py` chama `portal/derretimento_basal.py`, que lê aquele repositório e gera a seção (cadernos, um caderno de leitura por script e por módulo, fluxo e mapa das etapas). Corrija os cadernos lá, não aqui.

## Estrutura

```text
NOTEBOOK/
├── .readthedocs.yaml              # Configuração pronta para Read the Docs
├── .github/workflows/docs.yml     # Publicação automática opcional no GitHub Pages
├── construir_site.ps1             # Sincroniza notebooks, gera os 45 .ipynb e compila o HTML
├── abrir_jupyter.ps1              # Abre todos os 59 cadernos (.ipynb) para edição no Jupyter
├── sincronizar_notebooks.py       # Copia os 15 .ipynb didáticos/estudo de ../thwaites-dynamic-thinning/notebooks/
├── gerar_notebooks_scripts.py     # Converte os 45 scripts .py da cadeia em .ipynb editáveis por função
├── portal/                        # Monta a seção do derretimento basal a cada build
│   ├── fontes.py                  #   onde achar cada repositório de origem e em que commit ele está
│   ├── scripts_para_cadernos.py   #   script .py -> caderno de leitura, uma célula por função
│   └── derretimento_basal.py      #   cópia dos cadernos, cadernos de código, fluxo e mapa das etapas
├── tests/test_portal.py           # O código de cada caderno gerado é o do arquivo de origem
└── docs/
    ├── requirements.txt           # Dependências do build
    ├── Makefile                   # Build em Linux/macOS/WSL
    ├── source/
    │   ├── conf.py                # Configuração do Sphinx e tema RTD
    │   ├── index.md               # Página inicial e navegação lateral (toctree)
    │   ├── _static/custom.css     # Ajustes visuais para células de notebook e tabelas
    │   ├── getting_started/       # Origem, instalação e citação
    │   ├── example_notebooks/     # Cadernos didáticos (00–10)
    │   ├── estudo/                # Cadernos de física/matemática e estatística (+ soluções)
    │   ├── cadeia_scripts/        # 45 scripts da cadeia convertidos em .ipynb editáveis
    │   ├── derretimento_basal/    # index.md e arquitetura.md à mão; o resto é gerado (no .gitignore)
    │   ├── reference/             # Arquitetura, constantes e ecossistema
    │   └── about/                 # Contribuição e guia de publicação
    └── build/html/                # Site HTML gerado localmente (ignorado pelo git)
```

## Como editar os cadernos no Jupyter

```powershell
.\abrir_jupyter.ps1
```

## Como compilar localmente

O build precisa do repositório `thwaites-basal-melt-icesat2`. Ele é procurado no caminho da
variável `THWAITES_BASAL_MELT`, depois em `..\thwaites-basal-melt-icesat2` (pasta irmã) e depois
em `_externos\thwaites-basal-melt-icesat2`. Para conferir o montador: `python -m pytest tests`.

No PowerShell (dentro de `THWAITES-PROJECT\NOTEBOOK`):

```powershell
.\construir_site.ps1
```

Depois abra `docs\build\html\index.html` no navegador.

## Como publicar online (igual ao `icepyx.readthedocs.io`)

- **Read the Docs:** suba esta pasta para um repositório no GitHub e importe-o em [readthedocs.org](https://readthedocs.org/). O arquivo `.readthedocs.yaml` faz todo o resto automaticamente.
- **GitHub Pages:** ative **Settings → Pages → Source: GitHub Actions** no repositório; o workflow `.github/workflows/docs.yml` compila e publica automaticamente a cada push em `main`, uma vez por dia e quando o `thwaites-basal-melt-icesat2` avisa que mudou (`repository_dispatch` do tipo `cadernos-atualizados`).


