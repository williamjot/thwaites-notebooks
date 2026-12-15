"""Monta a seção "Derretimento basal" do portal a partir do repositório thwaites-basal-melt-icesat2.

Lê (nunca escreve) no repositório de origem e grava em ``docs/source/derretimento_basal/``:

- ``cadernos/``: cópia exata de ``notebooks/`` (cadernos 00–07, trilha de estudo e soluções, com os
  README.md). Cada README copiado ganha um sumário oculto (toctree) com os cadernos da pasta, para
  a navegação lateral; os .ipynb vão byte a byte, com as saídas gravadas;
- ``codigo/``: um caderno de leitura por script (``scripts/``, ``analises/``, ``figuras/``) e por
  módulo da biblioteca (``src/derretimento_basal/``), no mesmo caminho do repositório;
- ``mapa_etapas.md``: cópia de ``docs/MAPA_ETAPAS.md``;
- ``fluxo_etapas.md``: tabela das etapas tirada do ``Snakefile`` (dependências e identificador L).

Tudo isso está no .gitignore e é apagado e refeito a cada build. As páginas escritas à mão da seção
(``index.md``, ``arquitetura.md``) ficam ao lado e não são tocadas.
"""
from __future__ import annotations

import ast
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from portal import fontes
from portal.scripts_para_cadernos import converter, escrever

FONTE = fontes.BASAL
LIDOS = ("notebooks", "scripts", "analises", "figuras", "src", "docs/MAPA_ETAPAS.md", "Snakefile")
GERADOS = ("cadernos", "codigo", "mapa_etapas.md", "fluxo_etapas.md")

# títulos das pastas de código; pasta nova sem título aqui aparece com o próprio caminho
TITULOS = {
    "scripts/preparo": "Preparo da base",
    "scripts/erro_hidrostatico": "Erro da espessura hidrostática",
    "scripts/derretimento": "Derretimento lagrangiano",
    "scripts": "Utilitários da cadeia",
    "analises/verificacao_independente": "Verificação independente",
    "figuras/dados": "Dados das figuras",
    "figuras/relatorio": "Figuras do relatório",
    "src/derretimento_basal": "Biblioteca derretimento_basal",
}


@dataclass
class Etapa:
    nome: str
    script: str
    deps: list[str]
    config: str | None
    ident: str          # comentário do Snakefile: "L05 (com o estágio L04)"


@dataclass
class Resultado:
    raiz: Path
    commit: str
    sujo: bool
    cadernos: list[str] = field(default_factory=list)
    codigo: list[str] = field(default_factory=list)

    @property
    def origem_md(self) -> str:
        """Frase de origem do build, para a página da seção."""
        if not self.commit:
            return f"`{FONTE.nome}` (cópia local sem git)"
        txt = f"`{FONTE.nome}` no commit [`{self.commit[:7]}`]({FONTE.url}/tree/{self.commit})"
        return txt + (", com alterações locais ainda não commitadas" if self.sujo else "")


# --------------------------------------------------------------------------- Snakefile
def etapas_do_snakefile(raiz: Path) -> list[Etapa]:
    """Lê o dicionário ETAPAS do Snakefile linha a linha: valor literal e comentário do identificador."""
    texto = (raiz / "Snakefile").read_text(encoding="utf-8")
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


# --------------------------------------------------------------------------- cadernos
def _sumario(pasta: Path, base: Path) -> list[str]:
    """Entradas do sumário de uma pasta: seus cadernos, e cada subpasta pelo README ou pelos cadernos."""
    itens = [p.relative_to(base).with_suffix("").as_posix() for p in sorted(pasta.glob("*.ipynb"))]
    for sub in sorted(p for p in pasta.iterdir() if p.is_dir()):
        if (sub / "README.md").exists():
            itens.append((sub / "README").relative_to(base).as_posix())
        else:
            itens += _sumario(sub, base)
    return itens


def copiar_cadernos(raiz: Path, destino: Path) -> list[str]:
    origem = raiz / "notebooks"
    copiados = []
    for f in sorted(origem.rglob("*")):
        if f.is_file() and f.suffix in (".ipynb", ".md") and ".ipynb_checkpoints" not in f.parts:
            alvo = destino / f.relative_to(origem)
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, alvo)
            if f.suffix == ".ipynb":
                copiados.append(f.relative_to(origem).as_posix())
    if not (destino / "README.md").exists():
        (destino / "README.md").write_text("# Cadernos\n", encoding="utf-8")
    for readme in sorted(destino.rglob("README.md")):
        pasta = readme.parent
        itens = [p.relative_to(pasta).as_posix() for p in (pasta / i for i in _sumario(pasta, pasta))]
        if itens:
            with readme.open("a", encoding="utf-8") as fh:
                fh.write("\n\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + "\n".join(itens) + "\n```\n")
    return copiados


# --------------------------------------------------------------------------- código
def grupos_de_codigo(raiz: Path) -> list[tuple[str, list[Path]]]:
    """(pasta relativa, arquivos .py) de cada grupo, descobertos no repositório."""
    grupos: list[tuple[str, list[Path]]] = []
    for topo in ("scripts", "analises", "figuras"):
        for pasta in sorted(p for p in (raiz / topo).glob("*") if p.is_dir()):
            arquivos = sorted(p for p in pasta.glob("*.py") if p.name != "__init__.py")
            if arquivos:
                grupos.append((pasta.relative_to(raiz).as_posix(), arquivos))
    soltos = sorted(p for p in (raiz / "scripts").glob("*.py") if p.name != "__init__.py")
    if soltos:
        grupos.append(("scripts", soltos))
    lib = raiz / "src" / "derretimento_basal"
    grupos.append(("src/derretimento_basal",
                   sorted(p for p in lib.rglob("*.py") if p.name != "__init__.py")))
    return grupos


def _cabecalho(rel: str, titulo: str, etapa: Etapa | None, commit: str, eh_lib: bool) -> str:
    linhas = [f"# `{titulo}`", "", f"- **Arquivo:** [`{rel}`]({FONTE.link(rel, commit)})"]
    if etapa:
        linhas.append(f"- **Etapa do pré-registro:** {etapa.ident or '—'} (etapa `{etapa.nome}` do `Snakefile`)")
        if etapa.deps:
            linhas.append("- **Roda depois de:** " + ", ".join(f"`{d}`" for d in etapa.deps))
        if etapa.config:
            linhas.append(f"- **Parâmetros:** `config/{etapa.config}.yaml`")
    elif not eh_lib:
        linhas.append("- **Etapa do pré-registro:** nenhuma (fora do dicionário `ETAPAS` do `Snakefile`)")
    linhas += ["", "```{note}", "Vista de leitura, gerada a cada build do portal. O que vale é o arquivo no "
               f"repositório `{FONTE.nome}`; corrija lá, não aqui.", "```"]
    return "\n".join(linhas)


def _preparo(rel: str, eh_lib: bool) -> str:
    if eh_lib:
        modulo = rel.removeprefix("src/").removesuffix(".py").replace("/", ".")
        uso = [f"# Módulo da biblioteca. Use-o com:  import {modulo}"]
    else:
        uso = ["# O script roda da raiz daquele repositório:", f"#     python {rel}"]
    return "\n".join([
        f"# Vista de leitura de {rel} ({FONTE.nome}).",
        "# Para rodar por partes, abra este caderno com o ambiente daquele repositório",
        "# (conda env create -f environment.yml, que instala o pacote derretimento_basal)",
        "# e com config/caminhos.yaml apontando para os dados.",
        *uso,
        "from derretimento_basal import caminhos",
        'print("raiz do repositório:", caminhos.ROOT)',
    ]) + "\n"


def _em_ordem_de_execucao(grupos, etapas: list[Etapa]):
    """Grupos e arquivos na ordem do Snakefile; o que não é etapa vai depois, em ordem alfabética."""
    pos = {e.script: i for i, e in enumerate(etapas)}
    fim = len(etapas)

    def chave_arq(raiz_rel):
        return lambda a: (pos.get(f"{raiz_rel}/{a.name}", fim), a.as_posix())

    saida = []
    for pasta, arquivos in grupos:
        arquivos = sorted(arquivos, key=chave_arq(pasta))
        saida.append((min((pos.get(f"{pasta}/{a.name}", fim) for a in arquivos), default=fim), pasta, arquivos))
    return [(p, a) for _, p, a in sorted(saida, key=lambda t: (t[0], t[1].startswith("src/"), t[1]))]


def gerar_codigo(raiz: Path, destino: Path, commit: str, etapas: list[Etapa]) -> list[str]:
    por_script = {e.script: e for e in etapas}
    gerados = []
    indice = ["# Scripts e biblioteca", "",
              "Cada script e cada módulo da biblioteca do repositório, como caderno de leitura dividido "
              "por função, no mesmo caminho do repositório. Os originais não mudam; a ordem de execução "
              "está no [fluxo das etapas](../fluxo_etapas.md).", "", "```{toctree}", ":maxdepth: 2", ""]
    for pasta, arquivos in _em_ordem_de_execucao(grupos_de_codigo(raiz), etapas):
        eh_lib = pasta.startswith("src/")
        base = raiz / pasta
        nomes = []
        for arq in arquivos:
            rel = arq.relative_to(raiz).as_posix()
            titulo = arq.relative_to(base).as_posix() if eh_lib else arq.name
            fonte = arq.read_text(encoding="utf-8")
            execucao = None
            if "argparse" in fonte:
                execucao = (f'# import sys\n# sys.argv = ["{arq.name}"]   # acrescente os argumentos do cabeçalho, '
                            "se precisar\n# main()\n")
            nb = converter(fonte, cabecalho=_cabecalho(rel, titulo, por_script.get(rel), commit, eh_lib),
                           preparo=_preparo(rel, eh_lib), execucao=execucao)
            alvo = destino / pasta / arq.relative_to(base).with_suffix(".ipynb")
            escrever(nb, alvo)
            nomes.append(arq.relative_to(base).with_suffix("").as_posix())
            gerados.append(rel)
        titulo_grupo = TITULOS.get(pasta, pasta)
        pagina = [f"# {titulo_grupo}", "", f"Cadernos de leitura gerados de `{pasta}/`.", "",
                  "```{toctree}", ":maxdepth: 1", "", *nomes, "```", ""]
        (destino / pasta).mkdir(parents=True, exist_ok=True)
        (destino / pasta / "index.md").write_text("\n".join(pagina), encoding="utf-8")
        indice.append(f"{pasta}/index")
    indice += ["```", ""]
    (destino / "index.md").write_text("\n".join(indice), encoding="utf-8")
    return gerados


# --------------------------------------------------------------------------- páginas
def escrever_fluxo(etapas: list[Etapa], destino: Path) -> None:
    linhas = ["# Fluxo das etapas", "",
              "Tirado do dicionário `ETAPAS` do `Snakefile` de `thwaites-basal-melt-icesat2`, na ordem em "
              "que aparece lá. O identificador é o do pré-registro (comentário de cada linha); "
              "`snakemake -c1` roda a cadeia, `snakemake -c1 analises` e `snakemake -c1 figuras` o resto.", "",
              "| Etapa | Pré-registro | Script | Depende de | Parâmetros |", "|---|---|---|---|---|"]
    for e in etapas:
        link = f"[`{e.script}`](codigo/{Path(e.script).with_suffix('').as_posix()}.ipynb)"
        deps = ", ".join(f"`{d}`" for d in e.deps) or "—"
        cfg = f"`config/{e.config}.yaml`" if e.config else "—"
        linhas.append(f"| `{e.nome}` | {e.ident or '—'} | {link} | {deps} | {cfg} |")
    (destino / "fluxo_etapas.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def montar(destino: Path) -> Resultado:
    raiz = FONTE.localizar()
    commit, sujo = FONTE.versao(raiz, LIDOS)
    for nome in GERADOS:                      # só o que este módulo gera
        alvo = destino / nome
        if alvo.is_dir():
            shutil.rmtree(alvo)
        elif alvo.exists():
            alvo.unlink()
    destino.mkdir(parents=True, exist_ok=True)
    etapas = etapas_do_snakefile(raiz)
    r = Resultado(raiz=raiz, commit=commit, sujo=sujo)
    r.cadernos = copiar_cadernos(raiz, destino / "cadernos")
    r.codigo = gerar_codigo(raiz, destino / "codigo", commit, etapas)
    shutil.copy2(raiz / "docs" / "MAPA_ETAPAS.md", destino / "mapa_etapas.md")
    escrever_fluxo(etapas, destino)
    return r
