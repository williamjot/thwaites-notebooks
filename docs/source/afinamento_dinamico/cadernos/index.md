# Cadernos didáticos — adelgaçamento dinâmico da Thwaites

Onze cadernos Jupyter, em português, que explicam os métodos deste repositório para quem não é da área: contexto físico, matemática, estatística e modelagem, com parâmetros e critérios explicados um a um. Cada caderno ensina com **dados sintéticos** (gerados no próprio caderno, com resposta conhecida) e termina comparando com as **tabelas reais** salvas em `outputs/tables/`. Nos cadernos 01 a 09, a seção **Simulação com dados reais do projeto** refaz uma conta a partir das partes de uma tabela real (por exemplo, o balanço SMB − D ano a ano, ou a massa da intensificação faixa a faixa) e confere o resultado contra o valor oficial.

| Caderno | Assunto |
|---|---|
| [00](00_introducao_thwaites_icesat2.ipynb) | A Geleira Thwaites, o ICESat-2 e as perguntas do projeto |
| [01](01_atl06_controle_qualidade.ipynb) | O produto ATL06 e o controle de qualidade dos segmentos |
| [02](02_repeticao_de_trilha.ipynb) | Repetição de trilha: separar mudança no tempo de inclinação no espaço |
| [03](03_serie_temporal_por_ponto.ipynb) | Série temporal por ponto: tendência, sazonalidade e ajuste robusto |
| [04](04_interpolacao_validacao_cruzada.ipynb) | Interpolação espacial (krigagem) e validação cruzada por trilha |
| [05](05_altura_para_massa_incerteza.ipynb) | De altura para massa: firn, GIA e orçamento de incerteza |
| [06](06_balanco_entrada_saida.ipynb) | Balanço entrada–saída (IOM): fluxo nas portas e SMB |
| [07](07_gravimetria_grace_fechamento.ipynb) | Gravimetria GRACE, vazamento de sinal e fechamento entre métodos |
| [08](08_icesat_vs_icesat2_efeitos_fixos.ipynb) | ICESat × ICESat-2: efeitos fixos e bootstrap em dois níveis |
| [09](09_linhas_de_fluxo_registro_multimissao.ipynb) | Linhas de fluxo, ITS_LIVE e a propagação do adelgaçamento |
| [10](10_reproducao_completa_do_projeto.ipynb) | Reprodução completa: fechamento, sensibilidade, `pytest` e o plano do Snakemake |

**Como rodar**: abra a partir desta pasta (`notebooks/`), porque os cadernos leem `../outputs/tables`. Dependências: `numpy`, `pandas`, `matplotlib`, `scipy`; os cadernos 05, 08 e 10 usam também o pacote `thwaites_dyn` (`pip install -e .` na raiz), e o 10 roda o `pytest` e, se estiver instalado, o `snakemake`. Os cadernos já vêm executados, com saídas e figuras.

**O que os cadernos não são**: não reproduzem o pipeline (que lê dados brutos e fica em `scripts/`), e os exemplos sintéticos simplificam a realidade de propósito. Os números reais vêm sempre das tabelas, e as limitações do projeto aparecem nos cadernos em que pesam.

A pasta [`estudo/`](../estudo/index.md) tem um caderno de física e matemática e um de estatística, com exercícios de código e conferência automática. Comece por ela se o objetivo é aprender os métodos.

```{toctree}
:hidden:
:maxdepth: 1

00_introducao_thwaites_icesat2
01_atl06_controle_qualidade
02_repeticao_de_trilha
03_serie_temporal_por_ponto
04_interpolacao_validacao_cruzada
05_altura_para_massa_incerteza
06_balanco_entrada_saida
07_gravimetria_grace_fechamento
08_icesat_vs_icesat2_efeitos_fixos
09_linhas_de_fluxo_registro_multimissao
10_reproducao_completa_do_projeto
```
