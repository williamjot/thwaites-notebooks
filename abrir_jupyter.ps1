# Abre a pasta de cadernos (didáticos + cadeia de scripts) no Jupyter Notebook / JupyterLab
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
$docsDir = Join-Path $raiz "docs\source"
$venvPy = Join-Path $raiz ".venv\Scripts\python.exe"

# Verifica se jupyterlab ou notebook está instalado na .venv; se não, tenta o jupyter global ou instala jupyterlab na .venv
$temLab = & $venvPy -c "import importlib.util; print('1' if importlib.util.find_spec('jupyterlab') or importlib.util.find_spec('notebook') else '0')" 2>$null

if ($temLab -ne "1") {
    $globalJupyter = Get-Command jupyter -ErrorAction SilentlyContinue
    if ($globalJupyter) {
        Write-Host "Abrindo Jupyter global em $docsDir ..."
        & $globalJupyter.Source notebook $docsDir
        exit 0
    }
    Write-Host "Instalando jupyterlab na .venv local (apenas na primeira vez)..."
    & (Join-Path $raiz ".venv\Scripts\pip.exe") install jupyterlab -q
}

Write-Host "Abrindo JupyterLab em $docsDir ..."
& $venvPy -m jupyter lab $docsDir
