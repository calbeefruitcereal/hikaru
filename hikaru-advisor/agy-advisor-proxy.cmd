@echo off
setlocal
if defined ADVISOR_PYTHON (
    "%ADVISOR_PYTHON%" "%~dp0agy-advisor-proxy" %*
    goto :done
)
where py >nul 2>&1
if not errorlevel 1 (
    py -3 "%~dp0agy-advisor-proxy" %*
    goto :done
)
python "%~dp0agy-advisor-proxy" %*
:done
exit /b %ERRORLEVEL%
