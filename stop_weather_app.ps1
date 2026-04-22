$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Path

$targets = Get-CimInstance Win32_Process | Where-Object {
    $_.Name -eq "python.exe" -and
    $_.CommandLine -like "*streamlit run app.py*" -and
    $_.CommandLine -like "*$projectDir*"
}

if (-not $targets) {
    Write-Host "Процесс Streamlit не найден."
    exit 0
}

$targets | ForEach-Object {
    Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
    Write-Host "Остановлен процесс PID $($_.ProcessId)"
}
