"""Repositórios de onde o portal lê cadernos, documentos e código.

Cada fonte é procurada nesta ordem:

1. no caminho dado pela variável de ambiente da fonte (por exemplo ``THWAITES_BASAL_MELT``);
2. na pasta irmã deste repositório (``../<nome>``), o arranjo local do THWAITES-PROJECT;
3. em ``_externos/<nome>``, onde o GitHub Actions e o Read the Docs fazem o checkout.

Se nenhuma existir, o build para com uma mensagem que diz como resolver: uma seção vazia
publicada em silêncio seria pior que um build que falha.
"""
from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

RAIZ_PORTAL = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Fonte:
    nome: str          # nome do repositório (e da pasta irmã)
    url: str           # endereço no GitHub, sem barra no fim
    variavel: str      # variável de ambiente que aponta para um clone

    def candidatos(self) -> list[Path]:
        lista = []
        if os.environ.get(self.variavel):
            lista.append(Path(os.environ[self.variavel]))
        lista += [RAIZ_PORTAL.parent / self.nome, RAIZ_PORTAL / "_externos" / self.nome]
        return lista

    def localizar(self) -> Path:
        for p in self.candidatos():
            if (p / "notebooks").is_dir():
                return p.resolve()
        tentados = "\n".join(f"  - {p}" for p in self.candidatos())
        raise FileNotFoundError(
            f"Repositório {self.nome} não encontrado. Procurado em:\n{tentados}\n"
            f"Clone {self.url} ao lado deste repositório ou defina {self.variavel}."
        )

    def versao(self, raiz: Path, pastas: tuple[str, ...] = ()) -> tuple[str, bool]:
        """(commit, há alterações locais não commitadas nas pastas lidas). Sem git: ("", False)."""
        try:
            commit = subprocess.run(["git", "-C", str(raiz), "rev-parse", "HEAD"], capture_output=True,
                                    text=True, check=True).stdout.strip()
            sujo = subprocess.run(["git", "-C", str(raiz), "status", "--porcelain", "--", *pastas],
                                  capture_output=True, text=True, check=True).stdout.strip() != ""
        except (OSError, subprocess.CalledProcessError):
            return "", False
        return commit, sujo

    def link(self, caminho: str, commit: str = "") -> str:
        """Endereço do arquivo no GitHub, fixado no commit quando ele é conhecido."""
        return f"{self.url}/blob/{commit or 'main'}/{caminho}"


BASAL = Fonte(
    nome="thwaites-basal-melt-icesat2",
    url="https://github.com/williamjot/thwaites-basal-melt-icesat2",
    variavel="THWAITES_BASAL_MELT",
)

# Privado: o GitHub Actions do portal não o baixa. A seção do afinamento dinâmico é gerada numa
# máquina que tem o clone (sincronizar_notebooks.py) e versionada aqui.
DINAMICO = Fonte(
    nome="thwaites-dynamic-thinning",
    url="https://github.com/williamjot/thwaites-dynamic-thinning",
    variavel="THWAITES_DYNAMIC_THINNING",
)
