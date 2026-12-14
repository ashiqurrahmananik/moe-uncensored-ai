@echo off
rem MoE Uncensored AI - the command, from the repository folder.
rem
rem     moe                  this help
rem     moe setup            pick a model, download it, plan it
rem     moe start            the chat UI (8790) and the APIs (8000)
rem     moe agent            the coding agent in this terminal
rem
rem Works from any directory; everything after the command is passed through.
setlocal
cd /d "%~dp0"

set "MOE_PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "MOE_PY=py -3"
if not defined MOE_PY python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "MOE_PY=python"
if not defined MOE_PY (
    echo moe needs Python 3.10 or newer. Install it from python.org with
    echo "Add python.exe to PATH" ticked, then run this file again.
    pause
    exit /b 1
)

%MOE_PY% -m moe %*
exit /b %ERRORLEVEL%
