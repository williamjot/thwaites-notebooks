# Balanço de massa (altimetria, GRACE-FO e IOM)

Cadernos de leitura gerados dos arquivos de `scripts/balanco_massa/`, na ordem do `Snakefile`.

| Caderno | O que faz |
|---|---|
| [`calcular_massa_altimetria.py`](calcular_massa_altimetria.ipynb) | Massa por altimetria: M(t) = rho_i x integral de [dh(t) - dFAC(t) - U (t - T0)] dA. |
| [`calibrar_velocidade_sentinel1.py`](calibrar_velocidade_sentinel1.ipynb) | Velocidade por rastreamento de amplitude Sentinel-1 (IW GRDH, HH), para calibrar a escala |
| [`calcular_entrada_saida.py`](calcular_entrada_saida.ipynb) | Balanço de massa por entrada e saída (IOM): dM/dt = SMB - D, por ano, 2018-2025. |
| [`comparar_smb_mar.py`](comparar_smb_mar.ipynb) | SMB do MAR v3.14.3 (ERA5, 25 km, diário) como terceiro modelo de SMB. |
| [`processar_grace.py`](processar_grace.ipynb) | GRACE/GRACE-FO (JPL RL06.3 mascons v04, CRI) no domínio de integração, com fator de vazamento |
| [`fechar_balanco.py`](fechar_balanco.ipynb) | Fechamento do balanço de massa: altimetria, entrada e saída (IOM) e GRACE-FO. |

```{toctree}
:hidden:
:maxdepth: 1

calcular_massa_altimetria
calibrar_velocidade_sentinel1
calcular_entrada_saida
comparar_smb_mar
processar_grace
fechar_balanco
```
