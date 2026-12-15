"""Monta a seção "Derretimento basal" do portal a partir do repositório thwaites-basal-melt-icesat2.

A seção tem as mesmas partes da seção "Afinamento dinâmico", nas mesmas pastas:

- ``cadernos/``: cópia exata de ``notebooks/[0-9][0-9]_*.ipynb`` (byte a byte, com as saídas
  gravadas) e ``cadernos/index.md``, tirado de ``notebooks/README.md``;
- ``estudo/``: cópia de ``notebooks/estudo/*.ipynb`` e de ``estudo/solucoes/``, com
  ``estudo/index.md`` tirado de ``notebooks/estudo/README.md``;
- ``cadeia_scripts/``: um caderno de leitura por script e por módulo da biblioteca, por categoria,
  gerado por ``portal.cadeia`` (o mesmo gerador da seção do afinamento dinâmico);
- ``referencia/fluxo_etapas.md`` (tabela do dicionário ``ETAPAS`` do ``Snakefile``) e
  ``referencia/mapa_etapas.md`` (cópia de ``docs/MAPA_ETAPAS.md``).

Lê (nunca escreve) no repositório de origem. Tudo isso está no .gitignore e é apagado e refeito a
cada build. As páginas escritas à mão (``index.md`` e ``referencia/arquitetura.md``) não são tocadas.
"""
from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from portal import cadeia, fontes
from portal.cadeia import Categoria, Etapa

FONTE = fontes.BASAL
LIDOS = ("notebooks", "scripts", "analises", "figuras", "src", "docs/MAPA_ETAPAS.md", "Snakefile")
GERADOS = ("cadernos", "estudo", "cadeia_scripts", "referencia/fluxo_etapas.md", "referencia/mapa_etapas.md")

CATEGORIAS = [
    Categoria("preparo", "Preparo da base", "scripts/preparo"),
    Categoria("erro_hidrostatico", "Erro da espessura hidrostática", "scripts/erro_hidrostatico"),
    Categoria("derretimento", "Derretimento lagrangiano", "scripts/derretimento"),
    Categoria("verificacao_independente", "Verificação independente", "analises/verificacao_independente"),
    Categoria("figuras_dados", "Exportação de dados para figuras", "figuras/dados"),
    Categoria("figuras_relatorio", "Figuras do relatório", "figuras/relatorio"),
    Categoria("utilitarios", "Utilitários da cadeia", "scripts"),
    Categoria("biblioteca", "Biblioteca derretimento_basal", "src/derretimento_basal", recursivo=True),
]


@dataclass
class Resultado:
    raiz: Path
    commit: str
    sujo: bool
    cadernos: list[str] = field(default_factory=list)
    codigo: list[str] = field(default_factory=list)

    @property
    def origem_md(self) -> str:
        """Frase de origem do build, para as páginas da seção."""
        if not self.commit:
            return f"`{FONTE.nome}` (cópia local sem git)"
        txt = f"`{FONTE.nome}` no commit [`{self.commit[:7]}`]({FONTE.url}/tree/{self.commit})"
        return txt + (", com alterações locais ainda não commitadas" if self.sujo else "")


def etapas_do_snakefile(raiz: Path) -> list[Etapa]:
    return cadeia.etapas_do_snakefile(raiz)


def categorias(raiz: Path) -> list[Categoria]:
    return cadeia.descobrir_categorias(raiz, CATEGORIAS, ("scripts", "analises", "figuras"))


# --------------------------------------------------------------------------- referência
def escrever_fluxo(etapas: list[Etapa], destino: Path) -> None:
    linhas = ["# Fluxo das etapas", "",
              "Tirado do dicionário `ETAPAS` do `Snakefile` de `thwaites-basal-melt-icesat2`, na ordem em "
              "que aparece lá. A última coluna é o identificador da etapa no pré-registro (comentário de "
              "cada linha), que liga o código aos critérios escritos antes de cada teste; a correspondência "
              "completa está no [mapa das etapas](mapa_etapas.md).", "",
              "| Etapa | Script | Depende de | Parâmetros | Pré-registro |", "|---|---|---|---|---|"]
    por_pasta = {c.pasta: c.slug for c in CATEGORIAS}
    for e in etapas:
        pasta, nome = e.script.rsplit("/", 1)
        slug = por_pasta.get(pasta, pasta.replace("/", "_"))
        link = (f"[`{e.script}`](../cadeia_scripts/{slug}/{Path(nome).stem}.ipynb)" if e.script.endswith(".py")
                else f"`{e.script}`")
        deps = ", ".join(f"`{d}`" for d in e.deps) or "—"
        cfg = f"`config/{e.config}.yaml`" if e.config else "—"
        linhas.append(f"| `{e.nome}` | {link} | {deps} | {cfg} | {e.ident or '—'} |")
    (destino / "referencia").mkdir(parents=True, exist_ok=True)
    (destino / "referencia" / "fluxo_etapas.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def copiar_mapa(raiz: Path, destino: Path) -> None:
    """Copia docs/MAPA_ETAPAS.md; links relativos para arquivos do repositório viram links do GitHub."""
    texto = (raiz / "docs" / "MAPA_ETAPAS.md").read_text(encoding="utf-8")

    def absoluto(m: re.Match) -> str:
        alvo = m.group(2)
        if re.match(r"[a-z]+:", alvo) or alvo.startswith("#"):
            return m.group(0)
        partes: list[str] = []
        for p in (Path("docs") / alvo).as_posix().split("/"):
            if p == "..":
                partes.pop()
            elif p != ".":
                partes.append(p)
        return f"[{m.group(1)}]({FONTE.link('/'.join(partes))})"

    texto = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", absoluto, texto)
    (destino / "referencia").mkdir(parents=True, exist_ok=True)
    (destino / "referencia" / "mapa_etapas.md").write_text(texto, encoding="utf-8")


# --------------------------------------------------------------------------- montagem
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
    r = Resultado(raiz=raiz, commit=commit, sujo=sujo)
    r.cadernos = cadeia.copiar_cadernos(raiz, destino)
    r.codigo = cadeia.gerar(
        raiz, FONTE, commit, categorias(raiz), destino / "cadeia_scripts", pacote="derretimento_basal",
        titulo="Cadernos da cadeia de scripts",
        intro="Cada script da cadeia (`scripts/`), das verificações independentes (`analises/`), das "
              "figuras (`figuras/`) e cada módulo da biblioteca (`src/derretimento_basal/`) do "
              f"`{FONTE.nome}`, como caderno de leitura dividido por função. Os originais não mudam; "
              "a ordem de execução está no [fluxo das etapas](../referencia/fluxo_etapas.md).")
    escrever_fluxo(etapas_do_snakefile(raiz), destino)
    copiar_mapa(raiz, destino)
    return r
