"""Refaz a seção "Afinamento dinâmico" do portal a partir de thwaites-dynamic-thinning.

Copia os cadernos, a trilha de estudo e as soluções e gera um caderno de leitura por script e por
módulo da biblioteca, em docs/source/afinamento_dinamico/ (ver portal/afinamento_dinamico.py). A
seção é versionada aqui porque aquele repositório é privado; rode isto e faça o commit sempre que
os cadernos ou os scripts de lá mudarem. Não altera nada no repositório de origem.

O repositório é procurado em THWAITES_DYNAMIC_THINNING, depois na pasta irmã
../thwaites-dynamic-thinning e depois em _externos/ (portal/fontes.py). Ele precisa estar sem
alterações locais nas pastas lidas: o commit de origem vai nos links de cada caderno.

Uso (da raiz do portal):
    python sincronizar_notebooks.py
"""
from __future__ import annotations

from pathlib import Path

from portal import afinamento_dinamico

DESTINO = Path(__file__).resolve().parent / "docs" / "source" / "afinamento_dinamico"


def main() -> int:
    raiz, commit, cadernos, codigo = afinamento_dinamico.montar(DESTINO)
    print(f"{len(cadernos)} cadernos e {len(codigo)} arquivos de código de {raiz} ({commit[:7]}) "
          f"em {DESTINO}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
