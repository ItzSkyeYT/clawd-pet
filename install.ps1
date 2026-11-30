# Adds Clawd to the Start menu, and (if you say so) starts him at login and
# connects him to Claude Code. Build first with .\build.ps1.
#   .\install.ps1                          asks about each
#   .\install.ps1 -StartAtLogin -Hooks     no questions
#   .\install.ps1 -Uninstall               takes it all out again
param([switch]$StartAtLogin, [switch]$Hooks, [switch]$NoPrompt, [switch]$Uninstall)

$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$exe = Join-Path $PSScriptRoot "dist\Clawd\Clawd.exe"
$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python) { throw "Python is needed to run the Claude Code hook." }
if (-not (Test-Path $exe)) { throw "Build him first: .\build.ps1" }

function Invoke-Clawd([string[]]$arguments) {
    $p = Start-Process -FilePath $exe -ArgumentList $arguments -Wait -PassThru
    if ($p.ExitCode -ne 0) { throw "Clawd.exe $arguments failed (exit $($p.ExitCode))" }
}

function Confirm-Step($question) {
    if ($NoPrompt) { return $false }
    return (Read-Host "$question [y/N]") -match '^(y|yes)$'
}

if ($Uninstall) {
    & $python -c "import clawd_hook as h`ntry:`n    s = h.connect(h.socket_path(), 1); s.sendall(b'{\`"cmd\`": \`"quit\`"}\n'); s.close()`nexcept OSError:`n    pass"
    Invoke-Clawd "--uninstall"
    & $python tools\install_hooks.py --remove
    Write-Host "Removed. The folder itself is yours to delete."
    return
}

$asked = $StartAtLogin -or $Hooks
if (-not $asked) {
    $StartAtLogin = Confirm-Step "Start Clawd when you sign in?"
    $Hooks = Confirm-Step "Let him follow Claude Code (adds hooks to ~\.claude\settings.json)?"
}
if ($StartAtLogin) { Invoke-Clawd "--install", "--autostart" } else { Invoke-Clawd "--install" }
if ($Hooks) {
    & $python tools\install_hooks.py
    if ($LASTEXITCODE -ne 0) { throw "Installing the hooks failed" }
}
Write-Host "Done. 'Clawd' is in the Start menu (right-click it there to pin it to the taskbar)."
