@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "UV_HTTP_TIMEOUT=300"
set "HF_HUB_DOWNLOAD_TIMEOUT=300"
set "PYTHONUTF8=1"
where uv.exe >nul 2>&1
if not errorlevel 1 (
    set "RUNNER=uv.exe"
    goto run
)
set "RUNNER=.tools\uv.exe"
if exist "%RUNNER%" goto run
echo Downloading uv for Windows x64...
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; New-Item -ItemType Directory -Force '.tools' | Out-Null; $z='.tools\uv.zip'; Invoke-WebRequest -UseBasicParsing 'https://github.com/astral-sh/uv/releases/download/0.13.15/uv-x86_64-pc-windows-msvc.zip' -OutFile $z; if ((Get-FileHash $z -Algorithm SHA256).Hash -ne 'acd56d3aa1f34368c52f7f5d3230abdf3e17f43247c396c0096821f5219b5c6c') {throw 'uv checksum failed'}; Expand-Archive -LiteralPath $z -DestinationPath '.tools' -Force; Remove-Item $z"
if errorlevel 1 goto failed
:run
echo Starting Yunyi. First launch downloads Python and dependencies. Please keep this window open.
"%RUNNER%" run --frozen --python 3.12 python -u yunyi.py
if errorlevel 1 goto failed
popd
exit /b 0
:failed
echo Startup failed. Please see README.md for troubleshooting.
pause
popd
exit /b 1
