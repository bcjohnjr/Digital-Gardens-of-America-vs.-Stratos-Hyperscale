@echo off
setlocal
REM ------------------------------------------------------------------------------------------
REM  DGA / Stratos / Starmind -- download BPA wind and USGS river-temperature validation data
REM  Keep this file beside fetch_validation_data.py (the repository root is best) and double-click it.
REM  It installs four Python packages, downloads the public data (10-30 minutes) and writes
REM  DGA_validation_data_upload.zip in the same folder. Send that zip back for analysis.
REM ------------------------------------------------------------------------------------------
cd /d "%~dp0"

if not exist "fetch_validation_data.py" (
  echo fetch_validation_data.py must be in the same folder as this batch file.
  pause & exit /b 1
)

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
  echo Python 3 was not found. Install it from https://www.python.org/downloads/ ^(tick "Add python.exe to PATH"^), then run this file again.
  pause & exit /b 1
)

echo Using: %PY%
%PY% --version
echo.
echo Installing required packages ^(requests, pandas, openpyxl, xlrd^) ...
%PY% -m pip install --upgrade --quiet requests pandas openpyxl xlrd
if errorlevel 1 (
  echo Package installation failed. Check your internet connection and run this file again.
  pause & exit /b 1
)

echo.
echo Downloading BPA wind and USGS river data. This can take 10-30 minutes; it resumes if interrupted.
%PY% fetch_validation_data.py %*
if errorlevel 1 (
  echo.
  echo The download script stopped with an error. Please copy the error text above and send it back,
  echo with validation_data\fetch_validation_log.json if it exists.
  pause & exit /b 1
)

echo.
if exist "DGA_validation_data_upload.zip" (
  echo Done. Send this file back:  %CD%\DGA_validation_data_upload.zip
) else (
  echo Finished, but the upload zip was not created. Please send validation_data\fetch_validation_log.json back.
)
pause
endlocal
