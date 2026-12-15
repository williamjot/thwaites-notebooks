# THWAITES-PROJECT — Site de Cadernos (Read the Docs / Sphinx)

Base completa de documentação científica e cadernos interativos (*Jupyter Notebooks*) no mesmo formato de `icepyx.readthedocs.io`: **Sphinx** + **`sphinx_rtd_theme`** + **`myst-nb`** + **`sphinx-design`** + **`sphinx-copybutton`** + **MathJax**.

Reúne dois repositórios, cada um numa seção com **as mesmas partes, nas mesmas pastas**:

| Parte | `afinamento_dinamico/` (`thwaites-dynamic-thinning`) | `derretimento_basal/` (`thwaites-basal-melt-icesat2`) |
|---|---|---|
| `index.md` | visão geral, à mão | visão geral, à mão |
| `cadernos/` | cadernos 00–10 | cadernos 00–11 |
| `estudo/` | trilha de estudo e `solucoes/` | trilha de estudo e `solucoes/` |
| `cadeia_scripts/<categoria>/` | um caderno de leitura por script e por módulo de `thwaites_dyn` | um caderno de leitura por script e por módulo de `derretimento_basal` |
| `referencia/` | arquitetura e constantes, à mão | arquitetura (à mão), fluxo e mapa das etapas |
| como chega aqui | `python sincronizar_notebooks.py`, **versionado** (a origem é privada) | lido a cada build, **não versionado** (`.gitignore`) |

Os cadernos de leitura das duas seções saem do mesmo gerador (`portal/cadeia.py`), sem caminho fixo
de máquina; `tests/test_portal.py` confere que o código de cada um é o do arquivo de origem.
Corrija cadernos e scripts **na origem**, nunca aqui.

## Estrutura

```text
NOTEBOOK/
├── .readthedocs.yaml              # Configuração pronta para Read the Docs
├── .github/workflows/docs.yml     # Testes, build estrito e publicação no GitHub Pages
├── construir_site.ps1             # Sincroniza o afinamento dinâmico e compila o HTML
├── abrir_jupyter.ps1              # Abre os cadernos no Jupyter
├── sincronizar_notebooks.py       # Refaz docs/source/afinamento_dinamico/ a partir de thwaites-dynamic-thinning
├── portal/
│   ├── fontes.py                  #   onde achar cada repositório de origem e em que commit ele está
│   ├── cadeia.py                  #   cadernos, trilha e cadeia de scripts: o mesmo formato nas duas seções
│   ├── scripts_para_cadernos.py   #   script .py -> caderno de leitura, uma célula por função
│   ├── afinamento_dinamico.py     #   monta a seção do afinamento dinâmico (chamado por sincronizar_notebooks.py)
│   └── derretimento_basal.py      #   monta a seção do derretimento basal (chamado por conf.py a cada build)
├── tests/test_portal.py           # Fidelidade ao código de origem e simetria das seções
└── docs/
    ├── requirements.txt
    └── source/
        ├── conf.py                # Sphinx, montagem do derretimento basal e redirecionamento dos endereços antigos
        ├── index.md               # Página inicial e navegação lateral
        ├── getting_started/       # Origem, instalação e citação
        ├── afinamento_dinamico/   # index.md, cadernos/, estudo/, cadeia_scripts/, referencia/
        ├── derretimento_basal/    # index.md, cadernos/, estudo/, cadeia_scripts/, referencia/
        └── about/                 # Repositórios, contribuição e histórico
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


