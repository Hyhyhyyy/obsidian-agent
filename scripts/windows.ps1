param(
    [ValidateSet('install','configure','check','run','test')][string]$Action = 'check',
    [ValidateSet('planning_only','finance_only','knowledge_only','full')][string]$Preset = 'planning_only',
    [ValidateSet('en','ru')][string]$Locale = 'en'
)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
Set-Location $repoRoot
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONPATH = "$repoRoot;$repoRoot\finance_bot"
$python = Join-Path $repoRoot '.venv\Scripts\python.exe'
function Invoke-Python {
    & $python -X utf8 @args
    if ($LASTEXITCODE -ne 0) { throw "Python command failed (exit $LASTEXITCODE)." }
}
if ($Action -eq 'install') {
    if (!(Test-Path -LiteralPath $python)) {
        & python -X utf8 -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Python 3.10-3.12 is required.' }
    }
    Invoke-Python -m pip install -r requirements-core.txt -c constraints.txt
    if (!(Test-Path -LiteralPath '.env')) { Copy-Item -LiteralPath '.env.example' -Destination '.env' }
    Write-Host 'Edit .env, then run scripts/windows.ps1 configure. See docs/WINDOWS.md.'
    exit 0
}
if (!(Test-Path -LiteralPath $python)) { throw 'Run scripts/windows.ps1 install first.' }
switch ($Action) {
    'configure' {
        if (!(Test-Path -LiteralPath 'config/agent/capabilities.yaml')) {
            Invoke-Python scripts/apply_capabilities_profile.py --preset $Preset --write --patch-env
        }
        Invoke-Python scripts/setup/materialize_locale.py $Locale
        Invoke-Python scripts/setup/windows_materialize.py
        Invoke-Python scripts/scaffold_personalized_prompts.py
        Invoke-Python scripts/init_vault_layout.py
        Invoke-Python scripts/onboarding_status.py
    }
    'check' { Invoke-Python scripts/onboarding_smoke.py }
    'run' { Invoke-Python -m unified_bot.main }
    'test' {
        Invoke-Python -m pip install pytest pytest-asyncio
        Invoke-Python -m pytest -q
    }
}
