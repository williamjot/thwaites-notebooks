"""Monta a seção "Afinamento dinâmico" do portal a partir do repositório thwaites-dynamic-thinning.

Mesmas partes e mesmas pastas da seção "Derretimento basal" (ver ``portal/derretimento_basal.py``):

- ``cadernos/`` e ``estudo/`` (com ``solucoes/``): cópia exata dos cadernos de ``notebooks/`` e
  as páginas ``index.md`` tiradas dos README de lá;
- ``cadeia_scripts/``: um caderno de leitura por script e por módulo da biblioteca ``thwaites_dyn``,
  por categoria, gerado por ``portal.cadeia``.

Diferença: aquele repositório é privado e o GitHub Actions do portal não o baixa. Por isso esta
seção é gerada numa máquina que tem o clone (``python sincronizar_notebooks.py``) e **versionada** no
portal, enquanto a do derretimento basal é refeita a cada build. As páginas escritas à mão
(``index.md`` e ``referencia/``) não são tocadas.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from portal import cadeia, fontes
from portal.cadeia import Categoria

FONTE = fontes.DINAMICO
LIDOS = ("notebooks", "scripts", "analises", "figuras", "src", "Snakefile")
GERADOS = ("cadernos", "estudo", "cadeia_scripts")

CATEGORIAS = [
    Categoria("aquisicao", "Aquisição de dados", "scripts/aquisicao"),
    Categoria("altimetria", "Altimetria ICESat-2", "scripts/altimetria"),
    Categoria("balanco_massa", "Balanço de massa (altimetria, GRACE-FO e IOM)", "scripts/balanco_massa"),
    Categoria("adelgacamento", "Adelgaçamento dinâmico (ICESat × ICESat-2)", "scripts/adelgacamento"),
    Categoria("sensibilidade_massa", "Sensibilidade e auditoria do balanço", "analises/sensibilidade_massa"),
    Categoria("lagos_subglaciais", "Lagos subglaciais", "analises/lagos_subglaciais"),
    Categoria("figuras_dados", "Exportação de dados para figuras", "figuras/dados"),
    Categoria("utilitarios", "Utilitários da cadeia", "scripts"),
    Categoria("biblioteca", "Biblioteca thwaites_dyn", "src/thwaites_dyn", recursivo=True),
]


def categorias(raiz: Path) -> list[Categoria]:
    return cadeia.descobrir_categorias(raiz, CATEGORIAS, ("scripts", "analises", "figuras"))


def montar(destino: Path) -> tuple[Path, str, list[str], list[str]]:
    """Refaz as partes geradas da seção; devolve (origem, commit, cadernos copiados, código convertido)."""
    raiz = FONTE.localizar()
    commit, sujo = FONTE.versao(raiz, LIDOS)
    if sujo:
        raise RuntimeError(f"{raiz} tem alterações não commitadas em {LIDOS}: a seção versionada ficaria "
                           "sem commit de origem. Faça o commit lá (ou use um clone limpo) e rode de novo.")
    for nome in GERADOS:
        alvo = destino / nome
        if alvo.is_dir():
            shutil.rmtree(alvo)
    destino.mkdir(parents=True, exist_ok=True)
    cadernos = cadeia.copiar_cadernos(raiz, destino)
    codigo = cadeia.gerar(
        raiz, FONTE, commit, categorias(raiz), destino / "cadeia_scripts", pacote="thwaites_dyn",
        titulo="Cadernos da cadeia de scripts",
        intro="Cada script da cadeia principal (`scripts/`), das análises derivadas (`analises/`), da "
              "exportação de figuras (`figuras/dados/`) e cada módulo da biblioteca (`src/thwaites_dyn/`) "
              f"do `{FONTE.nome}`, como caderno de leitura dividido por função. Os originais não mudam; "
              "a ordem de execução está no `Snakefile` daquele repositório.")
    return raiz, commit, cadernos, codigo
