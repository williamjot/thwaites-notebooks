# Sincroniza os notebooks de thwaites-dynamic-thinning e compila o site HTML Sphinx
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPy = Join-Path $raiz ".venv\Scripts\python.exe"
$sphinx = Join-Path $raiz ".venv\Scripts\sphinx-build.exe"

if (-not (Test-Path $sphinx)) {
    Write-Host "Criando ambiente virtual local .venv e instalando dependencias..."
    python -m venv (Join-Path $raiz ".venv")
    & (Join-Path $raiz ".venv\Scripts\pip.exe") install -r (Join-Path $raiz "docs\requirements.txt")
}

Write-Host "1/3 Sincronizando notebooks didaticos..."
& $venvPy (Join-Path $raiz "sincronizar_notebooks.py")

Write-Host "2/3 Gerando notebooks editaveis dos 45 scripts da cadeia..."
& $venvPy (Join-Path $raiz "gerar_notebooks_scripts.py")

Write-Host "3/3 Compilando site HTML com Sphinx..."
& $sphinx -b html (Join-Path $raiz "docs\source") (Join-Path $raiz "docs\build\html")

$index = Join-Path $raiz "docs\build\html\index.html"
Write-Host ""
Write-Host "Site gerado com sucesso: $index"
