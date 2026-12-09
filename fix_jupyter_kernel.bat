@echo off
setlocal
echo ============================================================
echo   Fix Jupyter kernel in Cursor (signature bypass patch)
echo ============================================================
echo.
echo This will CLOSE Cursor, patch its extension bypass list, and
echo reopen Cursor. Save your work in other Cursor windows first.
echo.
pause
echo.
echo [1/3] Closing Cursor...
taskkill /IM Cursor.exe /F >nul 2>&1
timeout /t 3 /nobreak >nul
echo.
echo [2/3] Patching Cursor state database...
"%~dp0venv-lg\Scripts\python.exe" "%~dp0patch_bypass.py"
if errorlevel 1 (
  echo.
  echo *** PATCH FAILED - see the error above. Cursor was not changed. ***
  pause
  exit /b 1
)
echo.
echo [3/3] Relaunching Cursor...
start "" "%LOCALAPPDATA%\Programs\cursor\Cursor.exe"
echo.
echo Done! In Cursor: open a notebook, click "Select Kernel",
echo and choose "Python (venv-lg)".
echo.
timeout /t 6 /nobreak >nul
