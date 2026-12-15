# Sensibilidade e auditoria do balanço

Cadernos de leitura gerados dos arquivos de `analises/sensibilidade_massa/`, na ordem do `Snakefile`.

| Caderno | O que faz |
|---|---|
| [`testar_firn.py`](testar_firn.ipynb) | Sensibilidade da massa altimétrica ao modelo de firn. |
| [`testar_vazamento_grace.py`](testar_vazamento_grace.ipynb) | Testes do fator de vazamento k do GRACE-FO (1,34 na Thwaites). |
| [`testar_fechamento.py`](testar_fechamento.ipynb) | Testes da diferença entre altimetria e GRACE-FO de um lado e entrada e saída do outro |
| [`testar_espessura_bedmap3.py`](testar_espessura_bedmap3.ipynb) | Espessura na porta: Bedmap3 (Pritchard et al. 2025, 500 m) contra BedMachine v4.1. |
| [`testar_velocidade.py`](testar_velocidade.ipynb) | ITS_LIVE v2 contra MEaSUREs anual (NSIDC-0720) na descarga. |
| [`auditar_fechamento_critico.py`](auditar_fechamento_critico.ipynb) | Auditoria quantitativa dos quatro pontos críticos do fechamento de massa e do GLAS. |
| [`testar_velocidade_s1_inverno.py`](testar_velocidade_s1_inverno.ipynb) | Teste de sazonalidade da calibração Sentinel-1 (pares de inverno Jun–Ago vs verão Dez–Fev). |
| [`avaliar_firn_glas_gemb.py`](avaliar_firn_glas_gemb.ipynb) | Avaliação direta do firn GEMB v1.5 em 2003–2009 vs 2018–2025 no perfil ICESat -> ICESat-2. |
| [`testar_ablacoes_rebuttal.py`](testar_ablacoes_rebuttal.ipynb) | Ablações e testes de sensibilidade da matriz de rebuttal (protocolo ScientistTwo, D52). |

```{toctree}
:hidden:
:maxdepth: 1

testar_firn
testar_vazamento_grace
testar_fechamento
testar_espessura_bedmap3
testar_velocidade
auditar_fechamento_critico
testar_velocidade_s1_inverno
avaliar_firn_glas_gemb
testar_ablacoes_rebuttal
```
