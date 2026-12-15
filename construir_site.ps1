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

Write-Host "1/2 Sincronizando a secao Afinamento dinamico (cadernos, estudo e cadeia de scripts)..."
& $venvPy (Join-Path $raiz "sincronizar_notebooks.py")

Write-Host "2/2 Compilando site HTML com Sphinx (monta tambem a secao Derretimento basal)..."
& $sphinx -W --keep-going -b html (Join-Path $raiz "docs\source") (Join-Path $raiz "docs\build\html")

$index = Join-Path $raiz "docs\build\html\index.html"
Write-Host ""
Write-Host "Site gerado com sucesso: $index"
