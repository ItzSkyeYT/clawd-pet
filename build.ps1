# Builds dist\Clawd\Clawd.exe (the file to pin or start). Run: .\build.ps1
# Native tools write to stderr as they work, so check exit codes rather than stopping on stderr.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

function Assert-Success($what) { if ($LASTEXITCODE -ne 0) { throw "$what failed (exit $LASTEXITCODE)" } }

if (-not (Test-Path $python)) { python -m venv .venv; Assert-Success "Creating the environment" }
# (the winrt packages are how he learns the name of the song that's playing)
& $python -m pip install -q --disable-pip-version-check PyQt6 pyinstaller winrt-runtime `
    winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.Media.Control
Assert-Success "Installing PyQt6, PyInstaller and winrt"

# A running Clawd locks its own files: say goodbye to it first.
& $python -c "import clawd_hook as h`ntry:`n    s = h.connect(h.socket_path(), 1); s.sendall(b'{\`"cmd\`": \`"quit\`"}\n'); s.close()`nexcept OSError:`n    pass"
for ($i = 0; $i -lt 50; $i++) {
    $running = Get-Process Clawd -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$PSScriptRoot\*" }
    if (-not $running) { break }
    Start-Sleep -Milliseconds 100
}

$env:QT_QPA_PLATFORM = "offscreen"
& $python -c "from PyQt6.QtGui import QGuiApplication; app = QGuiApplication([]); import claude_pet; claude_pet.write_icon('build')"
Assert-Success "Drawing the icon"
Remove-Item Env:QT_QPA_PLATFORM

& $python -m PyInstaller --noconfirm --clean --log-level WARN --windowed --name Clawd `
    --specpath "$PSScriptRoot\build" --icon "$PSScriptRoot\build\clawd.ico" `
    --add-data "$PSScriptRoot\sprites;sprites" `
    --add-data "$PSScriptRoot\tools\install_hooks.py;tools" `
    --add-data "$PSScriptRoot\clawd_hook.py;." `
    --hidden-import copy --exclude-module tkinter --collect-all winrt `
    "$PSScriptRoot\claude_pet.py"
Assert-Success "PyInstaller"
Write-Host "Built $PSScriptRoot\dist\Clawd\Clawd.exe"
