param(
    [int]$Port = 8501
)

$ErrorActionPreference = "Stop"

$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectDir

$venvPython = Join-Path $projectDir ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    $pythonCandidate = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"

    if (-not (Test-Path $pythonCandidate)) {
        $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
        if ($pythonCmd) {
            $pythonCandidate = $pythonCmd.Source
        } else {
            throw "Python не найден. Установите Python 3.12+ и запустите скрипт снова."
        }
    }

    Write-Host "Создаю виртуальное окружение..."
    & $pythonCandidate -m venv .venv
}

Write-Host "Устанавливаю зависимости..."
& $venvPython -m pip install -r requirements.txt

$projectSecrets = Join-Path $projectDir ".streamlit\secrets.toml"
$globalSecrets = Join-Path $env:USERPROFILE ".streamlit\secrets.toml"
if (-not (Test-Path $projectSecrets) -and -not (Test-Path $globalSecrets) -and -not $env:OPENWEATHER_API_KEY) {
    Write-Warning "Не найден API-ключ OpenWeatherMap. Добавьте его в .streamlit/secrets.toml или в переменную OPENWEATHER_API_KEY."
}

Write-Host "Запускаю приложение: http://localhost:$Port"
${env:STREAMLIT_BROWSER_GATHER_USAGE_STATS} = "false"
& $venvPython -m streamlit run app.py --server.address 0.0.0.0 --server.port $Port
