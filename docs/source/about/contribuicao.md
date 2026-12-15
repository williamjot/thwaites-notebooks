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

```{warning}
Os cadernos 01–09 do afinamento dinâmico em `docs/source/example_notebooks/` foram editados aqui
(seções "Simulação com dados reais do projeto") e **diferem** dos originais em
`thwaites-dynamic-thinning/notebooks/`. Rodar `sincronizar_notebooks.py` (que `construir_site.ps1`
chama) copia os originais por cima e apaga essas seções. Antes de sincronizar, leve as seções para
o repositório de origem ou desfaça a cópia com `git checkout -- docs/source/example_notebooks`.
```

## Regras de integridade científica

- **Nenhum número sem tabela de origem:** todo valor citado em texto ou notebook deve corresponder a uma tabela versionada em `outputs/tables/` ou parâmetro em `config/*.yaml`.
- **Sem dados brutos no Git:** arquivos `.h5` brutos e credenciais `.netrc` nunca entram no repositório.
- **Saídas preservadas:** como o site usa `nb_execution_mode = "off"`, execute os notebooks localmente antes de sincronizá-los para que gráficos e tabelas apareçam renderizados no HTML final.
