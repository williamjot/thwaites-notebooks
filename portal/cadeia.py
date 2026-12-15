"""Cadernos de leitura da cadeia de scripts, no mesmo formato para as duas seções do portal.

As seções "Afinamento dinâmico" e "Derretimento basal" usam esta mesma função: um caderno por
script (e, no derretimento basal, por módulo da biblioteca), agrupados por categoria, com uma página
por categoria e uma página geral ``cadeia_scripts/index.md``. A ordem das categorias e dos scripts
dentro delas é a do dicionário ``ETAPAS`` do ``Snakefile`` de cada repositório.

Cabeçalho de cada caderno: nome do script, link para o arquivo no commit lido, a etapa do
``Snakefile`` com as dependências e o arquivo de parâmetros, e o docstring do script. Depois, uma
célula de preparo sem caminho fixo de máquina, e o código dividido por função (ver
``scripts_para_cadernos.converter``).
"""
from __future__ import annotations

import ast
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

from portal.fontes import Fonte
from portal.scripts_para_cadernos import converter, escrever


@dataclass
class Etapa:
    nome: str
    script: str
    deps: list[str]
    config: str | None
    ident: str          # comentário da linha no Snakefile (no derretimento basal, o identificador do pré-registro)


@dataclass(frozen=True)
class Categoria:
    slug: str           # pasta no portal
    titulo: str
    pasta: str          # pasta no repositório de origem
    recursivo: bool = False

    def arquivos(self, raiz: Path) -> list[Path]:
        base = raiz / self.pasta
        busca = base.rglob("*.py") if self.recursivo else base.glob("*.py")
        return sorted(p for p in busca if p.name != "__init__.py" and "__pycache__" not in p.parts)


def etapas_do_snakefile(raiz: Path) -> list[Etapa]:
    """Lê o dicionário ETAPAS do Snakefile linha a linha: valor literal e comentário da linha."""
    texto = (raiz / "Snakefile").read_text(encoding="utf-8")
    if "ETAPAS = {" not in texto:
        raise ValueError(f"{raiz / 'Snakefile'} não tem o dicionário ETAPAS: o formato mudou?")
    bloco = texto[texto.index("ETAPAS = {"):]
    bloco = bloco[:bloco.index("\n}")]
    etapas = []
    for linha in bloco.splitlines()[1:]:
        m = re.match(r'\s*"(\w+)":\s*(\(.*\)),\s*(?:#\s*(.*))?$', linha)
        if m:
            script, deps, cfg, _args = ast.literal_eval(m.group(2))
            etapas.append(Etapa(m.group(1), script, list(deps), cfg, (m.group(3) or "").strip()))
    if not etapas:
        raise ValueError("Nenhuma etapa lida do Snakefile: o formato do dicionário ETAPAS mudou?")
    return etapas


def _resumo(fonte: str) -> str:
    doc = ast.get_docstring(ast.parse(fonte)) or ""
    return doc.strip().splitlines()[0].replace("|", "\\|") if doc.strip() else ""


def _cabecalho(fonte_repo: Fonte, rel: str, etapa: Etapa | None, commit: str, eh_lib: bool) -> str:
    linhas = [f"# `{Path(rel).name}`", "", f"- **Arquivo de origem:** [`{rel}`]({fonte_repo.link(rel, commit)})"]
    if etapa:
        linhas.append(f"- **Etapa do `Snakefile`:** `{etapa.nome}`")
        if etapa.deps:
            linhas.append("- **Roda depois de:** " + ", ".join(f"`{d}`" for d in etapa.deps))
        if etapa.config:
            linhas.append(f"- **Parâmetros:** `config/{etapa.config}.yaml`")
    elif eh_lib:
        linhas.append("- **Módulo da biblioteca** (não é etapa: as etapas o importam)")
    else:
        linhas.append("- **Fora do `Snakefile`** (utilitário, não é etapa da cadeia)")
    linhas += ["", "```{note}", f"Vista de leitura gerada do repositório `{fonte_repo.nome}`. O que vale é o "
               "arquivo de lá; corrija-o lá, não aqui.", "```"]
    return "\n".join(linhas)


def _preparo(fonte_repo: Fonte, rel: str, eh_lib: bool, pacote: str) -> str:
    if eh_lib:
        modulo = rel.removeprefix("src/").removesuffix(".py").replace("/", ".")
        uso = [f"# Módulo da biblioteca. Use-o com:  import {modulo}"]
    else:
        uso = ["# O script roda da raiz daquele repositório:", f"#     python {rel}"]
    return "\n".join([
        f"# Vista de leitura de {rel} ({fonte_repo.nome}).",
        "# Para rodar por partes, abra este caderno com o ambiente daquele repositório",
        f"# (conda env create -f environment.yml, que instala o pacote {pacote})",
        "# e com os caminhos dos dados configurados lá (config/).",
        *uso,
        f"from {pacote} import caminhos",
        'print("raiz do repositório:", caminhos.ROOT)',
    ]) + "\n"


def _execucao(fonte: str, nome: str) -> str | None:
    if "argparse" not in fonte:
        return None
    return (f'# import sys\n# sys.argv = ["{nome}"]   # acrescente os argumentos do cabeçalho, se precisar\n'
            "# main()\n")


def gerar(raiz: Path, fonte_repo: Fonte, commit: str, categorias: list[Categoria], destino: Path, *,
          pacote: str, titulo: str, intro: str) -> list[str]:
    """Grava ``destino/<categoria>/<script>.ipynb``, as páginas das categorias e ``destino/index.md``.

    Devolve os caminhos (relativos à origem) dos arquivos convertidos.
    """
    etapas = etapas_do_snakefile(raiz)
    por_script = {e.script: e for e in etapas}
    ordem = {e.script: i for i, e in enumerate(etapas)}
    fim = len(etapas)

    grupos = []
    for cat in categorias:
        arquivos = cat.arquivos(raiz)
        if not arquivos:
            continue
        arquivos.sort(key=lambda a: (ordem.get(a.relative_to(raiz).as_posix(), fim), a.as_posix()))
        primeira = min(ordem.get(a.relative_to(raiz).as_posix(), fim) for a in arquivos)
        grupos.append((primeira, cat.pasta.startswith("src/"), cat, arquivos))
    grupos.sort(key=lambda g: (g[0], g[1]))

    gerados: list[str] = []
    linhas_idx = [f"# {titulo}", "", intro, "", "| Categoria | Pasta de origem | Cadernos |", "|---|---|---|"]
    toc = []
    for _, eh_lib, cat, arquivos in grupos:
        base = raiz / cat.pasta
        linhas = [f"# {cat.titulo}", "",
                  f"Cadernos de leitura gerados dos arquivos de `{cat.pasta}/`"
                  + (", na ordem do `Snakefile`." if not eh_lib else "."), "",
                  "| Caderno | O que faz |", "|---|---|"]
        nomes = []
        for arq in arquivos:
            rel = arq.relative_to(raiz).as_posix()
            fonte = arq.read_text(encoding="utf-8")
            nb = converter(fonte, cabecalho=_cabecalho(fonte_repo, rel, por_script.get(rel), commit, eh_lib),
                           preparo=_preparo(fonte_repo, rel, eh_lib, pacote), execucao=_execucao(fonte, arq.name))
            nome = arq.relative_to(base).with_suffix("").as_posix()
            escrever(nb, destino / cat.slug / f"{nome}.ipynb")
            nomes.append(nome)
            gerados.append(rel)
            linhas.append(f"| [`{arq.relative_to(base).as_posix()}`]({nome}.ipynb) | {_resumo(fonte)} |")
        linhas += ["", "```{toctree}", ":hidden:", ":maxdepth: 1", "", *nomes, "```", ""]
        (destino / cat.slug / "index.md").write_text("\n".join(linhas), encoding="utf-8")
        linhas_idx.append(f"| [{cat.titulo}]({cat.slug}/index.md) | `{cat.pasta}/` | {len(nomes)} |")
        toc.append(f"{cat.slug}/index")
    linhas_idx += ["", "```{toctree}", ":hidden:", ":maxdepth: 2", "", *toc, "```", ""]
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "index.md").write_text("\n".join(linhas_idx), encoding="utf-8")
    return gerados


def descobrir_categorias(raiz: Path, conhecidas: list[Categoria], topos: tuple[str, ...]) -> list[Categoria]:
    """As categorias conhecidas e mais uma por pasta nova com .py em ``topos`` (nada fica de fora calado)."""
    cobertas = {c.pasta for c in conhecidas}
    novas = []
    for topo in topos:
        for pasta in sorted(p for p in (raiz / topo).glob("*") if p.is_dir() and p.name != "__pycache__"):
            rel = pasta.relative_to(raiz).as_posix()
            if rel not in cobertas and any(pasta.glob("*.py")):
                novas.append(Categoria(rel.replace("/", "_"), rel, rel))
    return conhecidas + novas


# --------------------------------------------------------------------------- cadernos didáticos
def _pagina_da_pasta(readme: Path, titulo: str, itens: list[str], trocas: dict[str, str]) -> str:
    """index.md de uma pasta de cadernos: o README de origem (links ajustados) e o sumário oculto."""
    texto = readme.read_text(encoding="utf-8") if readme.exists() else f"# {titulo}\n"
    for velho, novo in trocas.items():
        texto = texto.replace(velho, novo)
    return texto.rstrip("\n") + "\n\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + "\n".join(itens) + "\n```\n"


def copiar_cadernos(raiz: Path, destino: Path) -> list[str]:
    """Copia os cadernos para ``cadernos/`` e a trilha para ``estudo/``; devolve os copiados."""
    origem = raiz / "notebooks"
    copiados: list[str] = []

    def copiar(arquivos, pasta: Path) -> list[str]:
        pasta.mkdir(parents=True, exist_ok=True)
        nomes = []
        for f in arquivos:
            shutil.copy2(f, pasta / f.name)
            copiados.append(f.relative_to(origem).as_posix())
            nomes.append(f.stem)
        return nomes

    principais = copiar(sorted(origem.glob("[0-9][0-9]_*.ipynb")), destino / "cadernos")
    estudo = copiar(sorted((origem / "estudo").glob("*.ipynb")), destino / "estudo")
    solucoes = copiar(sorted((origem / "estudo" / "solucoes").glob("*.ipynb")), destino / "estudo" / "solucoes")

    # Os README de origem apontam um para o outro com caminhos de lá; aqui as pastas são irmãs.
    (destino / "cadernos" / "index.md").write_text(_pagina_da_pasta(
        origem / "README.md", "Cadernos", principais,
        {"(estudo/README.md)": "(../estudo/index.md)"}), encoding="utf-8")
    (destino / "estudo" / "index.md").write_text(_pagina_da_pasta(
        origem / "estudo" / "README.md", "Trilha de estudo", estudo + [f"solucoes/{s}" for s in solucoes],
        {"(../README.md)": "(../cadernos/index.md)"}), encoding="utf-8")
    return copiados
