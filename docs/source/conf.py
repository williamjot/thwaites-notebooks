"""Configuração Sphinx + Read the Docs + MyST-NB para os notebooks da Geleira Thwaites.

Arquitetura baseada no mesmo stack de documentação científica do icepyx
(sphinx + sphinx_rtd_theme + myst_nb + sphinx_design + sphinx_copybutton).

As duas seções têm a mesma estrutura (cadernos/, estudo/, cadeia_scripts/, referencia/). A seção
"Derretimento basal" é montada aqui, no início de cada build, a partir do repositório
thwaites-basal-melt-icesat2 (portal/derretimento_basal.py); as páginas geradas ficam no .gitignore.
A seção "Afinamento dinâmico" é versionada (sincronizar_notebooks.py), porque a origem é privada.

No fim do build, cada endereço antigo do portal (antes da reorganização em seções paralelas) ganha
uma página que redireciona para o novo (ver ``_redirecionamentos``).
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


# -- Redirecionamento dos endereços antigos ------------------------------------
_MODELO_REDIR = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Página movida</title>
<meta http-equiv="refresh" content="0; url={url}"><link rel="canonical" href="{url}">
<meta name="robots" content="noindex"><script>location.replace({url_js} + location.hash);</script>
</head><body><p>Esta página mudou para <a href="{url}">{url}</a>.</p></body></html>
"""


def _redirecionamentos(app) -> dict[str, str]:
    """Página antiga -> página nova (nomes de documento, sem .html), só para páginas novas que existem."""
    docs = set(app.env.found_docs)
    m: dict[str, str] = {
        "reference/arquitetura": "afinamento_dinamico/referencia/arquitetura",
        "reference/constantes": "afinamento_dinamico/referencia/constantes",
        "reference/repositorios": "about/repositorios",
        "cadeia_scripts/index": "afinamento_dinamico/cadeia_scripts/index",
        "derretimento_basal/arquitetura": "derretimento_basal/referencia/arquitetura",
        "derretimento_basal/fluxo_etapas": "derretimento_basal/referencia/fluxo_etapas",
        "derretimento_basal/mapa_etapas": "derretimento_basal/referencia/fluxo_etapas",
        "derretimento_basal/referencia/mapa_etapas": "derretimento_basal/referencia/fluxo_etapas",
        "derretimento_basal/cadernos/04_advecao_e_ajuste_de_meng":
            "derretimento_basal/cadernos/04_advecao_e_ajuste_de_superficie",
        "derretimento_basal/cadernos/README": "derretimento_basal/cadernos/index",
        "derretimento_basal/cadernos/estudo/README": "derretimento_basal/estudo/index",
        "derretimento_basal/codigo/index": "derretimento_basal/cadeia_scripts/index",
    }
    for d in docs:
        if d.startswith("afinamento_dinamico/cadernos/") and not d.endswith("/index"):
            m["example_notebooks/" + d.rsplit("/", 1)[1]] = d
        elif d.startswith("afinamento_dinamico/estudo/") and not d.endswith("/index"):
            m[d.removeprefix("afinamento_dinamico/")] = d
        elif d.startswith("afinamento_dinamico/cadeia_scripts/"):
            m[d.removeprefix("afinamento_dinamico/")] = d
        elif d.startswith("derretimento_basal/estudo/") and not d.endswith("/index"):
            m["derretimento_basal/cadernos/estudo/" + d.removeprefix("derretimento_basal/estudo/")] = d
    # derretimento_basal/codigo/<pasta do repositório>/<arquivo> -> cadeia_scripts/<categoria>/<arquivo>
    from portal.derretimento_basal import CATEGORIAS
    for cat in CATEGORIAS:
        m[f"derretimento_basal/codigo/{cat.pasta}/index"] = f"derretimento_basal/cadeia_scripts/{cat.slug}/index"
        pref = f"derretimento_basal/cadeia_scripts/{cat.slug}/"
        for d in docs:
            if d.startswith(pref) and not d.endswith("/index"):
                m[f"derretimento_basal/codigo/{cat.pasta}/{d.removeprefix(pref)}"] = d
    return {velha: nova for velha, nova in m.items() if nova in docs and velha not in docs}


def _gravar_redirecionamentos(app, excecao) -> None:
    if excecao or app.builder.format != "html":
        return
    import html as _html
    import posixpath
    n = 0
    for velha, nova in _redirecionamentos(app).items():
        url = posixpath.relpath(nova, posixpath.dirname(velha) or ".") + ".html"
        alvo = Path(app.outdir) / f"{velha}.html"
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(_MODELO_REDIR.format(url=_html.escape(url, quote=True), url_js=repr(url)), encoding="utf-8")
        n += 1
    print(f"[portal] {n} páginas de redirecionamento dos endereços antigos")


def setup(app):
    app.connect("build-finished", _gravar_redirecionamentos)
