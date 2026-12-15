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
    cobertos = {a for c in db.categorias(ORIGEM) for a in c.arquivos(ORIGEM)}
    esperados = {p for topo in ("scripts", "analises", "figuras") for p in (ORIGEM / topo).rglob("*.py")}
    esperados |= set((ORIGEM / "src" / "derretimento_basal").rglob("*.py"))
    esperados = {p for p in esperados if p.name != "__init__.py" and "__pycache__" not in p.parts}
    assert cobertos == esperados
    for arq in sorted(cobertos):
        fonte = arq.read_text(encoding="utf-8")
        assert codigo_preservado(fonte, _converter(fonte)), arq


@precisa_origem
def test_snakefile_lido_tem_scripts_existentes_e_dependencias_validas():
    etapas = db.etapas_do_snakefile(ORIGEM)
    assert len(etapas) >= 10
    for e in etapas:
        assert (ORIGEM / e.script).exists(), e.script
        assert all(d in {x.nome for x in etapas} for d in e.deps), e.nome


def _sumario(pagina: Path) -> set[str]:
    """Entradas do último toctree de uma página."""
    bloco = pagina.read_text(encoding="utf-8").split("```{toctree}")[-1].split("```")[0]
    return {linha.strip() for linha in bloco.splitlines() if linha.strip() and not linha.startswith(":")}


@precisa_origem
def test_montar_gera_a_secao_com_as_partes_da_outra(tmp_path):
    destino = tmp_path / "derretimento_basal"
    (destino / "referencia").mkdir(parents=True)
    (destino / "index.md").write_text("à mão", encoding="utf-8")
    (destino / "referencia" / "arquitetura.md").write_text("à mão", encoding="utf-8")
    r = db.montar(destino)
    assert (destino / "index.md").read_text(encoding="utf-8") == "à mão"     # páginas à mão intactas
    assert (destino / "referencia" / "arquitetura.md").read_text(encoding="utf-8") == "à mão"
    nb = ORIGEM / "notebooks"
    esperados = {"cadernos": sorted(nb.glob("[0-9][0-9]_*.ipynb")), "estudo": sorted((nb / "estudo").glob("*.ipynb")),
                 "estudo/solucoes": sorted((nb / "estudo" / "solucoes").glob("*.ipynb"))}
    assert sorted(r.cadernos) == sorted(p.relative_to(nb).as_posix() for v in esperados.values() for p in v)
    for pasta, arqs in esperados.items():                                   # cópia byte a byte
        for f in arqs:
            assert (destino / pasta / f.name).read_bytes() == f.read_bytes()
    # todo caderno copiado está no sumário da sua página (senão o build estrito falha)
    assert {f.stem for f in esperados["cadernos"]} <= _sumario(destino / "cadernos" / "index.md")
    assert {f.stem for f in esperados["estudo"]} | {f"solucoes/{f.stem}" for f in esperados["estudo/solucoes"]} \
        <= _sumario(destino / "estudo" / "index.md")
    # cadeia de scripts: uma página por categoria, e cada caderno no sumário dela
    for cat in db.categorias(ORIGEM):
        if cat.arquivos(ORIGEM):
            itens = _sumario(destino / "cadeia_scripts" / cat.slug / "index.md")
            for a in cat.arquivos(ORIGEM):
                nome = a.relative_to(ORIGEM / cat.pasta).with_suffix("").as_posix()
                assert nome in itens and (destino / "cadeia_scripts" / cat.slug / f"{nome}.ipynb").exists()
    assert (destino / "referencia" / "fluxo_etapas.md").exists()
    assert (destino / "referencia" / "mapa_etapas.md").exists()
    # remontar não deixa sobra
    db.montar(destino)
    assert sorted(p.name for p in destino.iterdir()) == ["cadeia_scripts", "cadernos", "estudo", "index.md", "referencia"]


def test_secoes_tem_as_mesmas_partes():
    """As duas seções do portal têm as mesmas pastas e páginas de entrada."""
    fonte = RAIZ / "docs" / "source"
    for secao in ("afinamento_dinamico", "derretimento_basal"):
        assert (fonte / secao / "index.md").exists(), secao
        assert (fonte / secao / "referencia" / "arquitetura.md").exists(), secao
    dyn = fonte / "afinamento_dinamico"
    for parte in ("cadernos/index.md", "estudo/index.md", "cadeia_scripts/index.md"):
        assert (dyn / parte).exists(), parte
    indice = (fonte / "index.md").read_text(encoding="utf-8")
    for secao in ("afinamento_dinamico", "derretimento_basal"):
        for parte in ("index", "cadernos/index", "estudo/index", "cadeia_scripts/index", "referencia/arquitetura"):
            assert f"{secao}/{parte}" in indice, f"{secao}/{parte}"


def test_cadernos_versionados_do_afinamento_sao_fieis_ao_codigo():
    """Os cadernos de leitura versionados (afinamento dinâmico) não têm caminho de máquina."""
    for nb in sorted((RAIZ / "docs" / "source" / "afinamento_dinamico" / "cadeia_scripts").rglob("*.ipynb")):
        texto = nb.read_text(encoding="utf-8")
        assert ":\\\\" not in texto and "D:/" not in texto and "C:/" not in texto, nb
