# Altimetria ICESat-2

Cadernos de leitura gerados dos arquivos de `scripts/altimetria/`, na ordem do `Snakefile`.

| Caderno | O que faz |
|---|---|
| [`calcular_pontos_referencia.py`](calcular_pontos_referencia.ipynb) | Alturas por ciclo nos pontos de referência de repetição de trilha, em todas as RGT. |
| [`ajustar_series_pontos.py`](ajustar_series_pontos.ipynb) | Série temporal por ponto de referência (thwaites_dyn.altimetria.serie_ponto), em todas as RGT. |
| [`escolher_qc_por_erro.py`](escolher_qc_por_erro.ipynb) | Escolha do QC do ATL06 pelo erro medido em repetição de trilha. |
| [`interpolar_campo_dhdt.py`](interpolar_campo_dhdt.ipynb) | Campo contínuo de dh/dt (2018-2026), com o interpolador escolhido por validação cruzada que |
| [`montar_cubo_dh.py`](montar_cubo_dh.ipynb) | Cubo dh(x, y, t) por ciclo de 91 dias e série de volume da área de integração. |
| [`validar_com_atl15.py`](validar_com_atl15.ipynb) | Comparação do campo de dh/dt com o ATL15 r005 (A3, 1 km, ciclos 03-29). |
| [`calcular_dhdt_anual.py`](calcular_dhdt_anual.ipynb) | dh/dt da bacia da Thwaites ano a ano, em janelas anuais independentes. |

```{toctree}
:hidden:
:maxdepth: 1

calcular_pontos_referencia
ajustar_series_pontos
escolher_qc_por_erro
interpolar_campo_dhdt
montar_cubo_dh
validar_com_atl15
calcular_dhdt_anual
```
