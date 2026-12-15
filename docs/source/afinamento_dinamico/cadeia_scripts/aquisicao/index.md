# Aquisição de dados

Cadernos de leitura gerados dos arquivos de `scripts/aquisicao/`, na ordem do `Snakefile`.

| Caderno | O que faz |
|---|---|
| [`baixar_glas.py`](baixar_glas.ipynb) | Aquisição do ICESat/GLAS GLAH12 Release 34 (2003-2009) sobre o domínio. |
| [`recortar_itslive_elevacao.py`](recortar_itslive_elevacao.ipynb) | Recorte da Thwaites do registro multimissão de elevação do ITS_LIVE. |
| [`baixar_atl06.py`](baixar_atl06.ipynb) | Aquisição do ATL06 r007 sobre o domínio, de outubro de 2018 ao último grânulo publicado. |
| [`baixar_atl06_harmony.py`](baixar_atl06_harmony.ipynb) | Aquisição dos grânulos grandes pelo NASA Harmony (trajectory-subsetter). |
| [`baixar_auxiliares.py`](baixar_auxiliares.ipynb) | Dados auxiliares recortados ao domínio com margem. |
| [`inventariar_flags_atl06.py`](inventariar_flags_atl06.ipynb) | Inventário dos dados e das flags de qualidade do ATL06, sem aplicar QC. |
| [`verificar_aquisicao.py`](verificar_aquisicao.ipynb) | Conferência da aquisição (direta e Harmony) contra a lista do CMR. |

```{toctree}
:hidden:
:maxdepth: 1

baixar_glas
recortar_itslive_elevacao
baixar_atl06
baixar_atl06_harmony
baixar_auxiliares
inventariar_flags_atl06
verificar_aquisicao
```
