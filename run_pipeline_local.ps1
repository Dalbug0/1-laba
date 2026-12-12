# Локальный прогон этапов Jenkinsfile (для проверки без UI).
$ErrorActionPreference = "Continue"
Write-Output "=== Checkout ==="
Write-Output "Код получен из рабочей папки"
Get-ChildItem | Select-Object Name | Format-Table -AutoSize | Out-String | Write-Output

Write-Output "=== Setup ==="
python -m pip install -r requirements.txt -q
Write-Output "Зависимости установлены"

Write-Output "=== Lint ==="
python -m pylint geocoding.py main.py logger.py coordinate_format.py logger_config.py --fail-under=7.0
python -m flake8 geocoding.py main.py logger.py coordinate_format.py logger_config.py --max-line-length=100
python -m mypy geocoding.py main.py logger.py coordinate_format.py logger_config.py
python -m bandit -r ./ -x ./.pytest_cache,./__pycache__,./.git,./.github -f json -o bandit_report.json
Write-Output "Статический анализ завершён"

Write-Output "=== Test ==="
python -m pytest -q

Write-Output "=== Archive ==="
New-Item -ItemType Directory -Force -Path artifacts | Out-Null
"Build local" | Set-Content -LiteralPath "artifacts/build.txt" -Encoding UTF8
"Project lab2-vcs" | Add-Content -LiteralPath "artifacts/build.txt" -Encoding UTF8
Get-Content -LiteralPath "artifacts/build.txt"
Write-Output "Пайплайн завершён успешно!"
