# Contribuição e adição de novos cadernos

## Como adicionar um novo caderno ao site

1. Crie ou atualize o arquivo `.ipynb` em `thwaites-dynamic-thinning/notebooks/` (ou diretamente em `docs/source/example_notebooks/`).
2. Se o notebook vive em `thwaites-dynamic-thinning/notebooks/`, execute `python sincronizar_notebooks.py` para atualizar a cópia em `docs/source/`.
3. Inclua o nome do notebook (sem a extensão `.ipynb`) no bloco ```` ```{toctree} ```` de `docs/source/index.md`.
4. Recompile o site com `.\construir_site.ps1` (Windows) ou `sphinx-build -b html docs/source docs/build/html`.

## Cadernos e código do derretimento basal

- Os cadernos, o código e o mapa das etapas da seção **Derretimento basal** não são guardados aqui:
  o build os lê de `thwaites-basal-melt-icesat2` (pastas `notebooks/`, `scripts/`, `analises/`,
  `figuras/`, `src/` e `docs/MAPA_ETAPAS.md`). Para corrigir ou acrescentar um caderno, faça isso
  **naquele repositório**; o portal o pega no próximo build, sem mudar nada no `index.md`.
- Em `docs/source/derretimento_basal/` só `index.md` e `arquitetura.md` são escritos à mão. O resto é
  gerado e está no `.gitignore`.
- `python -m pytest tests` confere que cada caderno de código tem a mesma árvore sintática do
  arquivo de origem e que a seção cobre todos os scripts e cadernos do repositório.

```{note}
Os cadernos do afinamento dinâmico em `docs/source/example_notebooks/` e `docs/source/estudo/` são
cópias de `thwaites-dynamic-thinning/notebooks/`, feitas por `sincronizar_notebooks.py` (que
`construir_site.ps1` chama). Edite-os **na origem**, execute-os lá e sincronize: uma edição feita só
aqui é apagada na próxima sincronização.
```

## Regras de integridade científica

- **Nenhum número sem tabela de origem:** todo valor citado em texto ou notebook deve corresponder a uma tabela versionada em `outputs/tables/` ou parâmetro em `config/*.yaml`.
- **Sem dados brutos no Git:** arquivos `.h5` brutos e credenciais `.netrc` nunca entram no repositório.
- **Saídas preservadas:** como o site usa `nb_execution_mode = "off"`, execute os notebooks localmente antes de sincronizá-los para que gráficos e tabelas apareçam renderizados no HTML final.
