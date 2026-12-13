"""Converte os scripts Python da cadeia em thwaites-dynamic-thinning (scripts/,
analises/, figuras/dados/) em Jupyter Notebooks (.ipynb) editáveis e divididos
por seção/função dentro de THWAITES-PROJECT/NOTEBOOK/docs/source/cadeia_scripts/.

Não altera nenhum arquivo em thwaites-dynamic-thinning.
Uso: python gerar_notebooks_scripts.py
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

RAIZ_SITE = Path(__file__).resolve().parent
REPO = RAIZ_SITE.parent / "thwaites-dynamic-thinning"
DEST = RAIZ_SITE / "docs" / "source" / "cadeia_scripts"

CATEGORIAS = [
    ("aquisicao", "Aquisição de dados", REPO / "scripts" / "aquisicao"),
    ("altimetria", "Altimetria ICESat-2", REPO / "scripts" / "altimetria"),
    ("balanco_massa", "Balanço de massa (altimetria, GRACE-FO e IOM)", REPO / "scripts" / "balanco_massa"),
    ("adelgacamento", "Adelgaçamento dinâmico (ICESat × ICESat-2)", REPO / "scripts" / "adelgacamento"),
    ("sensibilidade_massa", "Sensibilidade e auditoria do balanço", REPO / "analises" / "sensibilidade_massa"),
    ("lagos_subglaciais", "Lagos subglaciais", REPO / "analises" / "lagos_subglaciais"),
    ("figuras_dados", "Exportação de dados para figuras", REPO / "figuras" / "dados"),
    ("utilitarios", "Utilitários da cadeia", REPO / "scripts"),
]


def _cell_md(texto: str) -> dict:
    linhas = texto.rstrip("\n").splitlines(keepends=True)
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": linhas if linhas else [""],
    }


def _cell_code(codigo: str) -> dict:
    linhas = codigo.rstrip("\n").splitlines(keepends=True)
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": linhas if linhas else [""],
    }


def _is_main_guard(node: ast.stmt) -> bool:
    if not isinstance(node, ast.If):
        return False
    test = node.test
    if isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) and test.left.id == "__name__":
        return True
    return False


def _segmentar_script(src: str, rel_path: str) -> list[dict]:
    """Quebra um script Python em células Markdown + Código usando AST."""
    linhas = src.splitlines(keepends=True)
    tree = ast.parse(src)
    doc_mod = ast.get_docstring(tree) or ""
    nome = Path(rel_path).name

    celulas: list[dict] = []

    # 1. Cabeçalho Markdown com docstring real do módulo
    cab = [f"# `{nome}`\n\n", f"**Arquivo de origem:** `{rel_path}`\n\n"]
    if doc_mod:
        cab.append(f"{doc_mod}\n")
    celulas.append(_cell_md("".join(cab)))

    # 2. Célula de preparação do ambiente para execução direta no Jupyter
    setup_code = (
        "# Preparação de caminho para importar a biblioteca thwaites_dyn a partir do Jupyter\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "REPO_ROOT = Path(r\"D:\\WILLIAM\\ARTIGO PIBIC ANTARTICA\\THWAITES-PROJECT\\thwaites-dynamic-thinning\")\n"
        "if str(REPO_ROOT / \"src\") not in sys.path:\n"
        "    sys.path.insert(0, str(REPO_ROOT / \"src\"))\n"
    )
    celulas.append(_cell_code(setup_code))

    # Pular a docstring inicial do módulo (se for o primeiro nó Expr(Constant(str)))
    nodes = list(tree.body)
    start_idx = 0
    if (
        nodes
        and isinstance(nodes[0], ast.Expr)
        and isinstance(nodes[0].value, ast.Constant)
        and isinstance(nodes[0].value.value, str)
    ):
        start_idx = 1

    # Agrupar imports e constantes iniciais antes da primeira def/class/main
    bloco_topo: list[ast.stmt] = []
    outros: list[ast.stmt] = []
    em_topo = True
    for nd in nodes[start_idx:]:
        if em_topo and not isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not _is_main_guard(nd):
            bloco_topo.append(nd)
        else:
            em_topo = False
            outros.append(nd)

    def _slice_lines(l1: int, l2: int) -> str:
        return "".join(linhas[l1 - 1 : l2])

    if bloco_topo:
        # Incluir comentários imediatamente acima se houver
        l_ini = bloco_topo[0].lineno
        l_fim = bloco_topo[-1].end_lineno or bloco_topo[-1].lineno
        celulas.append(_cell_md("## Imports e parâmetros"))
        celulas.append(_cell_code(_slice_lines(l_ini, l_fim)))

    # Agrupar statements soltos fora de def/class
    soltos: list[ast.stmt] = []

    def _flush_soltos() -> None:
        nonlocal soltos
        if not soltos:
            return
        l_ini = soltos[0].lineno
        l_fim = soltos[-1].end_lineno or soltos[-1].lineno
        celulas.append(_cell_code(_slice_lines(l_ini, l_fim)))
        soltos = []

    tem_main = False
    usa_argparse = "argparse" in src

    for nd in outros:
        if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            _flush_soltos()
            if nd.name == "main":
                tem_main = True
            l_ini = nd.lineno
            if nd.decorator_list:
                l_ini = min(l_ini, nd.decorator_list[0].lineno)
            l_fim = nd.end_lineno or nd.lineno
            doc_fn = ast.get_docstring(nd)
            titulo_sec = f"## `{nd.name}`"
            if doc_fn:
                primeira = doc_fn.strip().splitlines()[0]
                celulas.append(_cell_md(f"{titulo_sec}\n\n{primeira}"))
            else:
                celulas.append(_cell_md(titulo_sec))
            celulas.append(_cell_code(_slice_lines(l_ini, l_fim)))
        elif _is_main_guard(nd):
            _flush_soltos()
            # Substituir o bloco if __name__ == '__main__' por uma célula segura para Jupyter
            celulas.append(_cell_md("## Execução interativa\n\nDescomente a chamada abaixo para executar a etapa neste caderno."))
            if usa_argparse:
                exec_code = (
                    "# Este script usa argparse; no Jupyter passe argumentos explicitamente via sys.argv:\n"
                    "# import sys\n"
                    "# sys.argv = [\"notebook\"]  # acrescente flags se necessário (ex.: '--qc', 'central')\n"
                    "# main()\n"
                )
            elif tem_main:
                exec_code = "# main()\n"
            else:
                l_ini = nd.lineno
                l_fim = nd.end_lineno or nd.lineno
                exec_code = "\n".join("# " + ln for ln in _slice_lines(l_ini, l_fim).splitlines()) + "\n"
            celulas.append(_cell_code(exec_code))
        else:
            soltos.append(nd)

    _flush_soltos()
    return celulas


def _escrever_notebook(caminho: Path, celulas: list[dict]) -> None:
    for idx, cel in enumerate(celulas):
        if "id" not in cel:
            chave = f"{caminho.stem}-{idx}-{cel['cell_type']}".encode("utf-8")
            cel["id"] = hashlib.sha1(chave).hexdigest()[:12]
    nb = {
        "cells": celulas,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.11",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    total = 0
    indice_cats: list[tuple[str, str, list[str]]] = []

    for slug, titulo, pasta in CATEGORIAS:
        if not pasta.exists():
            continue
        # Para 'utilitarios' (raiz de scripts/), pegar apenas arquivos diretos (não subpastas)
        if slug == "utilitarios":
            arquivos = sorted(p for p in pasta.glob("*.py") if p.name != "__init__.py")
        else:
            arquivos = sorted(p for p in pasta.glob("*.py") if p.name != "__init__.py")
        if not arquivos:
            continue

        stems: list[str] = []
        for arq in arquivos:
            rel = arq.relative_to(REPO).as_posix()
            src = arq.read_text(encoding="utf-8")
            celulas = _segmentar_script(src, rel)
            alvo = DEST / slug / f"{arq.stem}.ipynb"
            _escrever_notebook(alvo, celulas)
            stems.append(arq.stem)
            total += 1

        # Criar página índice da categoria
        cat_md = [f"# {titulo}\n\n", f"Cadernos gerados automaticamente a partir dos scripts originais em `{pasta.relative_to(REPO).as_posix()}/`.\n\n"]
        cat_md.append("```{toctree}\n:maxdepth: 1\n\n")
        for st in stems:
            cat_md.append(f"{st}\n")
        cat_md.append("```\n")
        (DEST / slug / "index.md").write_text("".join(cat_md), encoding="utf-8")
        indice_cats.append((slug, titulo, stems))

    # Criar página índice geral da seção cadeia_scripts
    idx = [
        "# Cadernos da cadeia computacional (45 scripts)\n\n",
        "Todos os scripts Python da cadeia principal (`scripts/`), análises derivadas (`analises/`) e exportação de figuras (`figuras/dados/`) convertidos em cadernos `.ipynb` editáveis por função/bloco.\n\n",
        "```{note}\nOs arquivos originais em `thwaites-dynamic-thinning` permanecem intactos sob controle do `Snakefile`. Para abrir e editar estes cadernos no navegador, execute `.\\abrir_jupyter.ps1`.\n```\n\n",
        "```{toctree}\n:maxdepth: 2\n\n",
    ]
    for slug, _, _ in indice_cats:
        idx.append(f"{slug}/index\n")
    idx.append("```\n")
    (DEST / "index.md").write_text("".join(idx), encoding="utf-8")

    print(f"Gerados {total} cadernos .ipynb em {DEST} ({len(indice_cats)} categorias).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
