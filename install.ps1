# MoE Uncensored AI — one-line Windows installer.
#
#   irm https://raw.githubusercontent.com/ashiqurrahmananik/moe-uncensored-ai/main/install.ps1 | iex
#
# Clones (or updates) the repo into ~/moe-uncensored-ai, checks Python, then
# runs `moe check` so you see what your PC can run before downloading a model.
# Nothing is installed system-wide; delete the folder to remove everything.
$ErrorActionPreference = 'Stop'

$Repo = 'https://github.com/ashiqurrahmananik/moe-uncensored-ai.git'
$Target = Join-Path $HOME 'moe-uncensored-ai'

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw 'git is needed first: install it from https://git-scm.com, then run this again.'
}

if (Test-Path (Join-Path $Target '.git')) {
    Write-Host "Updating existing install in $Target"
    git -C $Target pull --ff-only
} else {
    Write-Host "Cloning MoE Uncensored AI into $Target"
    git clone $Repo $Target
}

Set-Location $Target

$python = $null
if (Get-Command py -ErrorAction SilentlyContinue) { $python = 'py -3' }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $python = 'python' }
if (-not $python) {
    throw 'Python 3.10+ is needed: install it from https://www.python.org with "Add python.exe to PATH" ticked, then run:  python -m moe check'
}

Write-Host ''
Write-Host 'Checking this PC (nothing is downloaded yet):'
Invoke-Expression "$python -m moe check"
$checkExit = $LASTEXITCODE

Write-Host ''
Write-Host 'Next steps:'
Write-Host '  cd ~/moe-uncensored-ai'
Write-Host '  .\moe.cmd setup     (pick a model, download it, plan it)'
Write-Host '  .\moe.cmd start     (chat UI + local APIs)'
Write-Host '  .\moe.cmd agent     (terminal coding agent)'
if ($checkExit -ne 0) {
    Write-Host '(moe check found no model that fits yet — free RAM/disk, then run it again.)'
}
