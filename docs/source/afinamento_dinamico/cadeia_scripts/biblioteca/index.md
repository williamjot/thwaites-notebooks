# Biblioteca thwaites_dyn

Cadernos de leitura gerados dos arquivos de `src/thwaites_dyn/`.

| Caderno | O que faz |
|---|---|
| [`altimetria/extrator.py`](altimetria/extrator.ipynb) | Extração de um grânulo ATL06 r007 para Parquet (contrato v3). |
| [`altimetria/glas.py`](altimetria/glas.ipynb) | Modelo de efeitos fixos ICESat contra ICESat-2: tabela de resíduos e ajuste. |
| [`altimetria/repeat_track.py`](altimetria/repeat_track.ipynb) | Alturas por ciclo em pontos de referência de repetição de trilha (como no ATL11), a partir |
| [`altimetria/serie_ponto.py`](altimetria/serie_ponto.ipynb) | Ajuste temporal robusto por ponto de referência, vetorizado por somas de grupo. |
| [`caminhos.py`](caminhos.ipynb) | Caminhos do projeto, definidos num só lugar. |
| [`config.py`](config.ipynb) | Leitura dos parâmetros das etapas em config/*.yaml. |
| [`constantes.py`](constantes.ipynb) | Constantes físicas e de referência usadas em mais de uma etapa. |
| [`geometria/dominio.py`](geometria/dominio.ipynb) | Domínio espacial do projeto. |
| [`geometria/mascara_apoiado.py`](geometria/mascara_apoiado.ipynb) | Máscara de gelo apoiado (500 m, grade do BedMachine v4.1) para o domínio. |
| [`interpolacao/amostragem.py`](interpolacao/amostragem.ipynb) | Amostragem de grades regulares em pontos arbitrários. |
| [`interpolacao/campo.py`](interpolacao/campo.ipynb) | Interpolação do campo de dh/dt com covariáveis (krigagem com deriva externa e alternativas). |
| [`interpolacao/covariaveis.py`](interpolacao/covariaveis.ipynb) | Covariáveis da krigagem com deriva externa (KED), amostradas em pontos arbitrários. |
| [`interpolacao/interp.py`](interpolacao/interp.ipynb) | Interpoladores espaciais. |
| [`massa/entrada_saida.py`](massa/entrada_saida.ipynb) | Funções do método de entrada e saída (IOM): interpolação bilinear, faces da porta e calibração da velocidade. |
| [`massa/firn_gia.py`](massa/firn_gia.ipynb) | Firn (FAC) e ajuste isostático (GIA) amostrados nas células da grade de massa. |
| [`massa/grace.py`](massa/grace.ipynb) | Mascons do GRACE/GRACE-FO: área das células, frações na bacia e campo de referência do ATL15. |
| [`massa/porta.py`](massa/porta.ipynb) | Dados e geometria da porta usados nos testes de fechamento do balanço de massa. |

```{toctree}
:hidden:
:maxdepth: 1

altimetria/extrator
altimetria/glas
altimetria/repeat_track
altimetria/serie_ponto
caminhos
config
constantes
geometria/dominio
geometria/mascara_apoiado
interpolacao/amostragem
interpolacao/campo
interpolacao/covariaveis
interpolacao/interp
massa/entrada_saida
massa/firn_gia
massa/grace
massa/porta
```
