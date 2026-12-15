"""Configuração Sphinx + Read the Docs + MyST-NB para os notebooks da Geleira Thwaites.

Arquitetura baseada no mesmo stack de documentação científica do icepyx
(sphinx + sphinx_rtd_theme + myst_nb + sphinx_design + sphinx_copybutton).

A seção "Derretimento basal" é montada aqui, no início de cada build, a partir do repositório
thwaites-basal-melt-icesat2 (ver portal/derretimento_basal.py e portal/fontes.py). As páginas
geradas ficam no .gitignore: o portal não guarda cópia dos cadernos nem do código daquele
repositório.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

_AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(_AQUI.parents[1]))          # raiz do portal, para importar portal/

from portal import derretimento_basal  # noqa: E402

_BASAL = derretimento_basal.montar(_AQUI / "derretimento_basal")
print(f"[portal] derretimento basal: {len(_BASAL.cadernos)} cadernos e {len(_BASAL.codigo)} arquivos "
      f"de código lidos de {_BASAL.raiz} ({_BASAL.commit[:7] or 'sem git'})")

# -- Informações do projeto --------------------------------------------------
project = "Thwaites — Cadernos ICESat-2"
copyright = "2026, William Jota — Instituto de Geociências, Universidade de Brasília"
author = "William Jota"
release = "2026.1"
language = "pt_BR"

# -- Extensões ---------------------------------------------------------------
extensions = [
    "myst_nb",
    "sphinx_rtd_theme",
    "sphinx_design",
    "sphinx_copybutton",
    "sphinx.ext.mathjax",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
]

# -- MyST / MyST-NB (Markdown + Jupyter Notebooks) ---------------------------
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "myst-nb",
    ".ipynb": "myst-nb",
}

myst_enable_extensions = [
    "amsmath",
    "colon_fence",
    "deflist",
    "dollarmath",
    "fieldlist",
    "html_admonition",
    "html_image",
    "substitution",
    "tasklist",
]

# Usadas nas páginas escritas à mão da seção do derretimento basal ({{ basal_origem }}).
myst_substitutions = {
    "basal_origem": _BASAL.origem_md,
    "basal_repo": f"[`{derretimento_basal.FONTE.nome}`]({derretimento_basal.FONTE.url})",
}

# Não reexecutar os notebooks durante o build do site: usa as saídas e gráficos
# já salvos em cada .ipynb (dispensa dados brutos pesados no Read the Docs).
nb_execution_mode = "off"
nb_merge_streams = True

# -- Botão de copiar em blocos de código -------------------------------------
copybutton_prompt_text = r">>> |\.\.\. |\$ |In \[\d*\]: | {2,5}\.\.\.: | {5,8}: "
copybutton_prompt_is_regexp = True

# -- Caminhos e exclusões ----------------------------------------------------
templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "**.ipynb_checkpoints"]

# -- Tema HTML (Read the Docs, igual ao icepyx.readthedocs.io) ---------------
html_theme = "sphinx_rtd_theme"
html_title = "Thwaites — Cadernos ICESat-2"
html_static_path = ["_static"]
html_css_files = ["custom.css", "caderno.css"]
html_js_files = ["caderno.js"]

html_theme_options = {
    "logo_only": False,
    "prev_next_buttons_location": "bottom",
    "style_external_links": True,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "navigation_depth": 3,
    "includehidden": True,
    "titles_only": False,
    "style_nav_header_background": "#1b4965",
}

# -- MathJax (equações LaTeX) ------------------------------------------------
mathjax3_config = {
    "tex": {
        "inlineMath": [["$", "$"], ["\\(", "\\)"]],
        "displayMath": [["$$", "$$"], ["\\[", "\\]"]],
    }
}
