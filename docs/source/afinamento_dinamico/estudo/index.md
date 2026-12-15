# Trilha de estudo

Cadernos para aprender os métodos deste repositório fazendo. Cada um tem exemplos resolvidos e
exercícios de código com conferência automática. Os dados são sintéticos, com resposta conhecida.

Ordem sugerida:

1. `01_fisica_e_matematica.ipynb` (8 exercícios): massa a partir de altura, firn e GIA, tensão motriz e lei de Glen, equação de continuidade, difusão do sinal de adelgaçamento, descarga numa porta de fluxo, vazamento do GRACE.
2. `02_estatistica.ipynb` (14 exercícios): mínimos quadrados e erro-padrão, MAD, ajuste L1 por IRLS e rejeição, pesos de Huber, autocorrelação, semivariograma e krigagem, validação cruzada por trilha, quadratura e Monte Carlo, bootstrap por grupos, efeitos fixos.
3. Os cadernos `00` a `09` da pasta acima, que aplicam esses métodos às tabelas reais do projeto.
4. Sensores (em preparação): como os instrumentos medem e de onde vêm os erros.

Como funciona cada exercício:

- a célula do exercício tem um esqueleto com `None` no lugar da resposta;
- a célula seguinte chama `confere(...)`, que responde "correto", "diferente do esperado" ou
  "ainda não resolvido";
- as soluções estão em `solucoes/`, com o mesmo nome do caderno.

Dependências: `numpy`, `pandas`, `matplotlib` e `scipy`. Abra os cadernos a partir desta pasta.

```{toctree}
:hidden:
:maxdepth: 1

01_fisica_e_matematica
02_estatistica
solucoes/01_fisica_e_matematica
solucoes/02_estatistica
```
