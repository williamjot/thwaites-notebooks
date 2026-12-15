# Contribuição e adição de novos cadernos

## Como as duas seções são organizadas

As seções **Afinamento dinâmico** e **Derretimento basal** têm as mesmas partes, nas mesmas pastas
de `docs/source/<seção>/`:

| Pasta | Conteúdo | Origem |
|---|---|---|
| `index.md` | visão geral da seção | escrita à mão |
| `cadernos/` | cadernos didáticos e `index.md` (do README de `notebooks/`) | cópia de `notebooks/` |
| `estudo/` | trilha de estudo, com `solucoes/` | cópia de `notebooks/estudo/` |
| `cadeia_scripts/<categoria>/` | um caderno de leitura por script e por módulo da biblioteca | `portal/cadeia.py` |
| `referencia/` | arquitetura e, no derretimento basal, fluxo e mapa das etapas | à mão e gerada |

Um caderno novo em `notebooks/` de qualquer dos dois repositórios entra sozinho na sua seção: o
sumário de `cadernos/index.md` é montado a partir dos arquivos. Não é preciso mexer no `index.md`.

## Cadernos e código do afinamento dinâmico

1. Crie ou atualize o caderno em `thwaites-dynamic-thinning/notebooks/`, execute-o lá e faça o commit.
2. Rode `python sincronizar_notebooks.py` aqui: ele refaz `docs/source/afinamento_dinamico/cadernos/`,
   `estudo/` e `cadeia_scripts/` a partir daquele repositório.
3. Faça o commit aqui. Esta seção é versionada porque o repositório de origem é privado e o GitHub
   Actions do portal não o baixa.

## Cadernos e código do derretimento basal

- Os cadernos, o código e o mapa das etapas da seção **Derretimento basal** não são guardados aqui:
  o build os lê de `thwaites-basal-melt-icesat2` (pastas `notebooks/`, `scripts/`, `analises/`,
  `figuras/`, `src/` e `docs/MAPA_ETAPAS.md`). Para corrigir ou acrescentar um caderno, faça isso
  **naquele repositório**; o portal o pega no próximo build, sem mudar nada no `index.md`.
- Em `docs/source/derretimento_basal/` só `index.md` e `referencia/arquitetura.md` são escritos à mão.
  O resto é gerado e está no `.gitignore`.
- `python -m pytest tests` confere que cada caderno de código tem a mesma árvore sintática do
  arquivo de origem e que a seção cobre todos os scripts e cadernos do repositório.

```{note}
Os cadernos das duas seções são cópias. Edite-os **na origem** e execute-os lá: uma edição feita só
aqui é apagada na próxima sincronização (afinamento dinâmico) ou no próximo build (derretimento basal).
```

## Regras de integridade científica

- **Nenhum número sem tabela de origem:** todo valor citado em texto ou notebook deve corresponder a uma tabela versionada em `outputs/tables/` ou parâmetro em `config/*.yaml`.
- **Sem dados brutos no Git:** arquivos `.h5` brutos e credenciais `.netrc` nunca entram no repositório.
- **Saídas preservadas:** como o site usa `nb_execution_mode = "off"`, execute os notebooks localmente antes de sincronizá-los para que gráficos e tabelas apareçam renderizados no HTML final.
