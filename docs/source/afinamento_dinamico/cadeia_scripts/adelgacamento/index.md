# Adelgaçamento dinâmico (ICESat × ICESat-2)

Cadernos de leitura gerados dos arquivos de `scripts/adelgacamento/`, na ordem do `Snakefile`.

| Caderno | O que faz |
|---|---|
| [`propagar_adelgacamento.py`](propagar_adelgacamento.ipynb) | Avanço do adelgaçamento dinâmico para o interior, só com ICESat-2 (2019-2025). |
| [`comparar_glas_icesat2.py`](comparar_glas_icesat2.ipynb) | Perfil de adelgaçamento 2003-2009 (ICESat/GLAS) contra 2019-2025 (ICESat-2) por célula. |
| [`ajustar_efeitos_fixos_glas.py`](ajustar_efeitos_fixos_glas.ipynb) | Perfil de adelgaçamento dinâmico ICESat contra ICESat-2 por modelo de efeitos fixos, com o |
| [`resumir_sensibilidade_glas.py`](resumir_sensibilidade_glas.ipynb) | Resumo da sensibilidade da comparação ICESat contra ICESat-2 (Tabela S1 do manuscrito). |
| [`calcular_massa_intensificacao.py`](calcular_massa_intensificacao.ipynb) | Massa equivalente da intensificação do adelgaçamento dinâmico. |
| [`mapear_glas_interpolado.py`](mapear_glas_interpolado.ipynb) | Mapas contínuos do adelgaçamento dinâmico 2003-2009 (ICESat), 2018-2026 (ICESat-2) e da |
| [`tracar_perfis_fluxo.py`](tracar_perfis_fluxo.ipynb) | Perfis ao longo de linhas de fluxo da Thwaites: leito, superfície, velocidade e adelgaçamento |
| [`medir_area_desequilibrio.py`](medir_area_desequilibrio.ipynb) | Adelgaçamento dinâmico contra velocidade e área da bacia em desequilíbrio, nas duas épocas |
| [`validar_serie_itslive.py`](validar_serie_itslive.ipynb) | Registro multimissão ITS_LIVE (NSIDC-0782; Nilsson et al. 2022): comparação com a taxa |

```{toctree}
:hidden:
:maxdepth: 1

propagar_adelgacamento
comparar_glas_icesat2
ajustar_efeitos_fixos_glas
resumir_sensibilidade_glas
calcular_massa_intensificacao
mapear_glas_interpolado
tracar_perfis_fluxo
medir_area_desequilibrio
validar_serie_itslive
```
