# Instalação e ambiente

## 1. Ambiente da cadeia científica (`thwaites-dynamic-thinning`)

Para executar os scripts da cadeia ou rodar os cadernos interativamente com os resultados versionados em `outputs/tables/`:

```bash
conda env create -f environment.yml
conda activate thwaites-dyn
pip install -e .
pytest
```

```{note}
Para aquisição de novos dados da NASA (ATL06, GLAH12), as credenciais do **NASA Earthdata** devem ser configuradas localmente em `~/.netrc` ou via variáveis de ambiente. Grânulos `.h5` brutos nunca são mantidos em disco após a extração das variáveis necessárias.
```

## 2. Compilar este site de cadernos localmente

Dentro da pasta `THWAITES-PROJECT/NOTEBOOK/`:

```powershell
# No Windows (PowerShell): sincroniza os notebooks e compila o HTML
.\construir_site.ps1
```

Ou manualmente com o Sphinx:

```bash
pip install -r docs/requirements.txt
python sincronizar_notebooks.py
sphinx-build -b html docs/source docs/build/html
```

O site compilado fica em `docs/build/html/index.html` e pode ser aberto diretamente no navegador.
