@echo off
setlocal
if defined ADVISOR_PYTHON (
    "%ADVISOR_PYTHON%" "%~dp0codex-advisor" %*
    goto :done
)
where py >nul 2>&1
if not errorlevel 1 (
    py -3 "%~dp0codex-advisor" %*
    goto :done
)
python "%~dp0codex-advisor" %*
:done
exit /b %ERRORLEVEL%
