# THWAITES-PROJECT — Site de Cadernos (Read the Docs / Sphinx)

Base completa de documentação científica e cadernos interativos (*Jupyter Notebooks*) no mesmo formato de `icepyx.readthedocs.io`: **Sphinx** + **`sphinx_rtd_theme`** + **`myst-nb`** + **`sphinx-design`** + **`sphinx-copybutton`** + **MathJax**.

## Estrutura

```text
NOTEBOOK/
├── .readthedocs.yaml              # Configuração pronta para Read the Docs
├── .github/workflows/docs.yml     # Publicação automática opcional no GitHub Pages
├── construir_site.ps1             # Sincroniza notebooks, gera os 45 .ipynb e compila o HTML
├── abrir_jupyter.ps1              # Abre todos os 59 cadernos (.ipynb) para edição no Jupyter
├── sincronizar_notebooks.py       # Copia os 14 .ipynb didáticos/estudo de ../thwaites-dynamic-thinning/notebooks/
├── gerar_notebooks_scripts.py     # Converte os 45 scripts .py da cadeia em .ipynb editáveis por função
└── docs/
    ├── requirements.txt           # Dependências do build
    ├── Makefile                   # Build em Linux/macOS/WSL
    ├── source/
    │   ├── conf.py                # Configuração do Sphinx e tema RTD
    │   ├── index.md               # Página inicial e navegação lateral (toctree)
    │   ├── _static/custom.css     # Ajustes visuais para células de notebook e tabelas
    │   ├── getting_started/       # Origem, instalação e citação
    │   ├── example_notebooks/     # Cadernos didáticos (00–09)
    │   ├── estudo/                # Cadernos de física/matemática e estatística (+ soluções)
    │   ├── cadeia_scripts/        # 45 scripts da cadeia convertidos em .ipynb editáveis
    │   ├── reference/             # Arquitetura, constantes e ecossistema
    │   └── about/                 # Contribuição e guia de publicação
    └── build/html/                # Site HTML gerado localmente (ignorado pelo git)
```

## Como editar os cadernos no Jupyter

```powershell
.\abrir_jupyter.ps1
```

## Como compilar localmente

No PowerShell (dentro de `THWAITES-PROJECT\NOTEBOOK`):

```powershell
.\construir_site.ps1
```

Depois abra `docs\build\html\index.html` no navegador.

## Como publicar online (igual ao `icepyx.readthedocs.io`)

- **Read the Docs:** suba esta pasta para um repositório no GitHub e importe-o em [readthedocs.org](https://readthedocs.org/). O arquivo `.readthedocs.yaml` faz todo o resto automaticamente.
- **GitHub Pages:** ative **Settings → Pages → Source: GitHub Actions** no repositório; o workflow `.github/workflows/docs.yml` compila e publica automaticamente a cada push em `main`.
