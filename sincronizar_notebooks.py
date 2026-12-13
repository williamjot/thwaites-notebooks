"""Sincroniza os Jupyter Notebooks didáticos de thwaites-dynamic-thinning/notebooks/
para a árvore de fontes do Sphinx (docs/source/example_notebooks e docs/source/estudo).

Não modifica nenhum arquivo no repositório de origem.
Uso: python sincronizar_notebooks.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

RAIZ_SITE = Path(__file__).resolve().parent
ORIGEM = RAIZ_SITE.parent / "thwaites-dynamic-thinning" / "notebooks"
DEST_EXEMPLOS = RAIZ_SITE / "docs" / "source" / "example_notebooks"
DEST_ESTUDO = RAIZ_SITE / "docs" / "source" / "estudo"


def main() -> int:
    if not ORIGEM.exists():
        raise FileNotFoundError(f"Pasta de origem não encontrada: {ORIGEM}")

    DEST_EXEMPLOS.mkdir(parents=True, exist_ok=True)
    DEST_ESTUDO.mkdir(parents=True, exist_ok=True)

    copiados = 0
    # Notebooks principais 00..09
    for nb in sorted(ORIGEM.glob("*.ipynb")):
        shutil.copy2(nb, DEST_EXEMPLOS / nb.name)
        copiados += 1

    # Cadernos de estudo e soluções
    estudo_orig = ORIGEM / "estudo"
    if estudo_orig.exists():
        for nb in sorted(estudo_orig.rglob("*.ipynb")):
            rel = nb.relative_to(estudo_orig)
            alvo = DEST_ESTUDO / rel
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(nb, alvo)
            copiados += 1

    print(f"Sincronizados {copiados} notebooks para {RAIZ_SITE / 'docs' / 'source'}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
