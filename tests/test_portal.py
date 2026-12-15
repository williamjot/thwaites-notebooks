"""Confere o montador da seção do derretimento basal (portal/).

Os testes que leem o repositório thwaites-basal-melt-icesat2 são pulados se ele não for achado
(ver portal/fontes.py); no GitHub Actions ele é baixado antes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from portal import derretimento_basal as db  # noqa: E402
from portal import fontes  # noqa: E402
from portal.scripts_para_cadernos import codigo_preservado, converter  # noqa: E402

try:
    ORIGEM = fontes.BASAL.localizar()
except FileNotFoundError:
    ORIGEM = None
precisa_origem = pytest.mark.skipif(ORIGEM is None, reason="thwaites-basal-melt-icesat2 não encontrado")

EXEMPLO = '''"""Docstring do módulo com <lingua_data>."""
import os

# constante comentada
A = 1


# comentário solto acima da função
@staticmethod
def f(x):
    """Resumo de f.

    Mais texto."""
    return x + A


B = f(2)


class C:
    pass


if __name__ == "__main__":
    f(3)
'''


def _converter(fonte):
    return converter(fonte, cabecalho="# t", preparo="pass\n")


def test_converter_preserva_o_codigo_e_os_comentarios():
    nb = _converter(EXEMPLO)
    assert codigo_preservado(EXEMPLO, nb)
    texto = json.dumps(nb, ensure_ascii=False)
    assert "comentário solto acima da função" in texto and "constante comentada" in texto
    assert "<lingua_data>" in "".join(nb["cells"][0]["source"])       # docstring em bloco de texto
    assert "```text" in "".join(nb["cells"][0]["source"])
    assert "# if __name__" in texto and "#     f(3)" in texto           # bloco principal comentado


def test_codigo_preservado_acusa_falta():
    nb = _converter(EXEMPLO)
    nb["cells"] = [c for c in nb["cells"] if "class C" not in "".join(c["source"])]
    assert not codigo_preservado(EXEMPLO, nb)


def test_fonte_respeita_variavel_de_ambiente(tmp_path, monkeypatch):
    (tmp_path / "notebooks").mkdir()
    monkeypatch.setenv(fontes.BASAL.variavel, str(tmp_path))
    assert fontes.BASAL.localizar() == tmp_path.resolve()


def test_fonte_ausente_falha_com_mensagem(tmp_path, monkeypatch):
    f = fontes.Fonte("repo-que-nao-existe-xyz", "https://exemplo", "VAR_QUE_NAO_EXISTE_XYZ")
    with pytest.raises(FileNotFoundError, match="VAR_QUE_NAO_EXISTE_XYZ"):
        f.localizar()


@precisa_origem
def test_todo_arquivo_de_codigo_da_origem_vira_caderno_fiel():
    grupos = db.grupos_de_codigo(ORIGEM)
    cobertos = {a for _, arqs in grupos for a in arqs}
    esperados = {p for topo in ("scripts", "analises", "figuras") for p in (ORIGEM / topo).rglob("*.py")}
    esperados |= set((ORIGEM / "src" / "derretimento_basal").rglob("*.py"))
    esperados = {p for p in esperados if p.name != "__init__.py" and "__pycache__" not in p.parts}
    assert cobertos == esperados
    for arq in sorted(cobertos):
        fonte = arq.read_text(encoding="utf-8")
        assert codigo_preservado(fonte, _converter(fonte)), arq


@precisa_origem
def test_snakefile_lido_tem_identificador_e_scripts_existentes():
    etapas = db.etapas_do_snakefile(ORIGEM)
    assert len(etapas) >= 10
    for e in etapas:
        assert (ORIGEM / e.script).exists(), e.script
        assert e.ident.startswith("L"), e.nome
        assert all(d in {x.nome for x in etapas} for d in e.deps), e.nome


@precisa_origem
def test_montar_gera_a_secao_completa(tmp_path):
    destino = tmp_path / "derretimento_basal"
    (destino).mkdir()
    (destino / "index.md").write_text("à mão", encoding="utf-8")
    r = db.montar(destino)
    assert (destino / "index.md").read_text(encoding="utf-8") == "à mão"     # página à mão intacta
    nbs = sorted(p.relative_to(ORIGEM / "notebooks").as_posix() for p in (ORIGEM / "notebooks").rglob("*.ipynb"))
    assert sorted(r.cadernos) == nbs
    for rel in nbs:                                                          # cópia byte a byte
        assert (destino / "cadernos" / rel).read_bytes() == (ORIGEM / "notebooks" / rel).read_bytes()
    # todo caderno copiado está em algum sumário (senão o Sphinx avisa e o build estrito falha)
    citados = set()
    for readme in (destino / "cadernos").rglob("README.md"):
        bloco = readme.read_text(encoding="utf-8").split("```{toctree}")[-1]
        for linha in bloco.splitlines():
            if linha and not linha.startswith((":", "`")):
                citados.add((readme.parent / linha).relative_to(destino / "cadernos").as_posix())
    assert {n.removesuffix(".ipynb") for n in nbs} <= citados
    assert (destino / "mapa_etapas.md").read_bytes() == (ORIGEM / "docs" / "MAPA_ETAPAS.md").read_bytes()
    assert (destino / "fluxo_etapas.md").exists() and (destino / "codigo" / "index.md").exists()
    # remontar não deixa sobra
    db.montar(destino)
    assert sorted(p.name for p in destino.iterdir()) == sorted(
        ["index.md", "cadernos", "codigo", "mapa_etapas.md", "fluxo_etapas.md"])
