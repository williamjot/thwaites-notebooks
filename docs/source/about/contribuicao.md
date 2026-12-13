# Contribuição e adição de novos cadernos

## Como adicionar um novo caderno ao site

1. Crie ou atualize o arquivo `.ipynb` em `thwaites-dynamic-thinning/notebooks/` (ou diretamente em `docs/source/example_notebooks/`).
2. Se o notebook vive em `thwaites-dynamic-thinning/notebooks/`, execute `python sincronizar_notebooks.py` para atualizar a cópia em `docs/source/`.
3. Inclua o nome do notebook (sem a extensão `.ipynb`) no bloco ```` ```{toctree} ```` de `docs/source/index.md`.
4. Recompile o site com `.\construir_site.ps1` (Windows) ou `sphinx-build -b html docs/source docs/build/html`.

## Regras de integridade científica

- **Nenhum número sem tabela de origem:** todo valor citado em texto ou notebook deve corresponder a uma tabela versionada em `outputs/tables/` ou parâmetro em `config/*.yaml`.
- **Sem dados brutos no Git:** arquivos `.h5` brutos e credenciais `.netrc` nunca entram no repositório.
- **Saídas preservadas:** como o site usa `nb_execution_mode = "off"`, execute os notebooks localmente antes de sincronizá-los para que gráficos e tabelas apareçam renderizados no HTML final.
