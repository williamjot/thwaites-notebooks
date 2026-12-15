"""Converte um script Python num caderno .ipynb de leitura, dividido por função.

O caderno é uma vista do script, não uma cópia para editar: o original continua no repositório
de origem e é o que vale. Estrutura do caderno:

1. cabeçalho em Markdown (título, etapa, link para o arquivo no commit do build) e o docstring do
   módulo num bloco de texto, para que `<lingua_data>` e o alinhamento não se percam no Markdown;
2. uma célula de preparo (dada por quem chama), que explica como rodar com o ambiente do
   repositório, sem caminho fixo de máquina;
3. "Imports e parâmetros": tudo o que vem antes da primeira função;
4. uma seção por função ou classe, com a primeira linha do docstring como resumo;
5. "Execução interativa" no lugar do bloco ``if __name__ == "__main__":``, comentada.

As células com código do script levam a etiqueta ``codigo-original``; `codigo_preservado` confere
que, juntas, elas têm a mesma árvore sintática do script (sem o docstring e o bloco principal).
Comentários soltos logo acima de uma função vão com ela.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

ETIQUETA = "codigo-original"


def _md(texto: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": texto.rstrip("\n").splitlines(keepends=True) or [""]}


def _code(codigo: str, original: bool = False) -> dict:
    meta = {"tags": [ETIQUETA]} if original else {}
    return {"cell_type": "code", "execution_count": None, "metadata": meta, "outputs": [],
            "source": codigo.rstrip("\n").splitlines(keepends=True) or [""]}


def _guarda_principal(no: ast.stmt) -> bool:
    return (isinstance(no, ast.If) and isinstance(no.test, ast.Compare)
            and isinstance(no.test.left, ast.Name) and no.test.left.id == "__name__")


def _tem_docstring(arvore: ast.Module) -> bool:
    b = arvore.body
    return bool(b) and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
        and isinstance(b[0].value.value, str)


def _inicio_com_comentarios(linhas: list[str], inicio: int, limite: int) -> int:
    """Sobe a partir da linha `inicio` (1-based) enquanto houver comentário colado, sem passar de `limite`."""
    i = inicio
    while i - 1 > limite and linhas[i - 2].lstrip().startswith("#"):
        i -= 1
    return i


def converter(fonte: str, *, cabecalho: str, preparo: str, execucao: str | None = None) -> dict:
    """Devolve o caderno (dicionário nbformat 4) de um script.

    cabecalho: Markdown do topo (sem o docstring, que é acrescentado aqui);
    preparo: código da célula de preparo;
    execucao: código da célula de execução interativa; None monta uma padrão.
    """
    linhas = fonte.splitlines(keepends=True)
    arvore = ast.parse(fonte)
    doc = ast.get_docstring(arvore, clean=True) or ""
    corpo = arvore.body[1:] if _tem_docstring(arvore) else list(arvore.body)
    fim_doc = arvore.body[0].end_lineno if _tem_docstring(arvore) else 0

    def trecho(a: int, b: int) -> str:
        return "".join(linhas[a - 1:b])

    topo = cabecalho.rstrip("\n") + "\n"
    if doc:
        topo += "\n```text\n" + doc + "\n```\n"
    celulas = [_md(topo), _md("## Preparo"), _code(preparo)]

    usado_ate = fim_doc            # última linha já posta numa célula
    i = 0
    # 1. tudo antes da primeira função/classe/bloco principal
    while i < len(corpo) and not isinstance(corpo[i], (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
            and not _guarda_principal(corpo[i]):
        i += 1
    if i:
        a = _inicio_com_comentarios(linhas, corpo[0].lineno, usado_ate)
        b = corpo[i - 1].end_lineno
        celulas += [_md("## Imports e parâmetros"), _code(trecho(a, b), original=True)]
        usado_ate = b

    tem_main = any(isinstance(n, ast.FunctionDef) and n.name == "main" for n in corpo)
    soltos: list[ast.stmt] = []

    def descarregar() -> None:
        nonlocal soltos, usado_ate
        if soltos:
            a = _inicio_com_comentarios(linhas, soltos[0].lineno, usado_ate)
            b = soltos[-1].end_lineno
            celulas.append(_code(trecho(a, b), original=True))
            usado_ate = b
            soltos = []

    for no in corpo[i:]:
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            descarregar()
            ini = min([no.lineno] + [d.lineno for d in no.decorator_list])
            a = _inicio_com_comentarios(linhas, ini, usado_ate)
            resumo = (ast.get_docstring(no) or "").strip().splitlines()
            titulo = f"## `{no.name}`" + (f"\n\n{resumo[0]}" if resumo else "")
            celulas += [_md(titulo), _code(trecho(a, no.end_lineno), original=True)]
            usado_ate = no.end_lineno
        elif _guarda_principal(no):
            descarregar()
            if execucao is None:
                if tem_main:
                    execucao = "# main()   # descomente para rodar a etapa (veja os argumentos no cabeçalho)\n"
                else:
                    execucao = "".join("# " + ln if ln.strip() else ln
                                       for ln in trecho(no.lineno, no.end_lineno).splitlines(keepends=True))
            celulas += [_md("## Execução interativa\n\nNo script, este é o bloco "
                            "`if __name__ == \"__main__\":`. Aqui fica comentado: descomente para rodar."),
                        _code(execucao)]
            usado_ate = no.end_lineno
        else:
            soltos.append(no)
    descarregar()
    return {
        "cells": celulas,
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def escrever(caderno: dict, caminho: Path) -> None:
    """Grava o caderno com ids de célula estáveis (o mesmo script dá o mesmo arquivo)."""
    for k, c in enumerate(caderno["cells"]):
        c["id"] = hashlib.sha1(f"{caminho.stem}-{k}-{c['cell_type']}".encode()).hexdigest()[:12]
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(caderno, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def codigo_preservado(fonte: str, caderno: dict) -> bool:
    """As células `codigo-original`, juntas, têm a mesma AST do script sem docstring e sem o bloco principal."""
    arvore = ast.parse(fonte)
    corpo = arvore.body[1:] if _tem_docstring(arvore) else list(arvore.body)
    esperado = ast.Module(body=[n for n in corpo if not _guarda_principal(n)], type_ignores=[])
    codigo = "\n".join("".join(c["source"]) for c in caderno["cells"]
                       if c["cell_type"] == "code" and ETIQUETA in c["metadata"].get("tags", []))
    return ast.dump(ast.parse(codigo)) == ast.dump(esperado)
