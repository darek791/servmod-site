@echo off
rem Starts the ServMod chat gateway and the Cloudflare tunnel (hidden-ish, minimized) and installs itself in the Windows Startup folder.
cd /d "%~dp0"
rem winget adds cloudflared to PATH only for NEW sessions; double-clicked scripts may not see it, so find the exe
set "CF=cloudflared"
if exist "%ProgramFiles(x86)%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles(x86)%\cloudflared\cloudflared.exe"
if exist "%ProgramFiles%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles%\cloudflared\cloudflared.exe"
if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\cloudflared.exe" set "CF=%LOCALAPPDATA%\Microsoft\WinGet\Links\cloudflared.exe"
if "%CF%"=="cloudflared" for /f "delims=" %%i in ('where /r "%ProgramFiles(x86)%" cloudflared.exe 2^>nul') do set "CF=%%i"
if "%CF%"=="cloudflared" for /f "delims=" %%i in ('where /r "%ProgramFiles%" cloudflared.exe 2^>nul') do set "CF=%%i"
set "SU=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\servmod_chat_start.cmd"
> "%SU%" echo @echo off
>> "%SU%" echo call "%~dp0chat_start.cmd" run
if /i "%1"=="run" goto go
echo Autostart installed: %SU%
:go
rem the gateway: skip if something already answers on port 11500
curl -s http://127.0.0.1:11500/health >nul 2>&1 || start "ServMod chat gateway" /min cmd /c "python "%~dp0chat_gateway.py" > "%~dp0chat_gateway.log" 2>&1"
rem always restart the tunnel: a leftover cloudflared.exe (e.g. from a closed window) can be running without a connection
taskkill /f /im cloudflared.exe >nul 2>&1
start "ServMod chat tunnel" /min cmd /c ""%CF%" tunnel --config "%USERPROFILE%\.cloudflared\config-servmod-chat.yml" run servmod-chat > "%~dp0chat_tunnel.log" 2>&1"
echo cloudflared: %CF%
timeout /t 10 >nul
curl -s http://127.0.0.1:11500/health
echo.
curl -s https://llm.servmod.com/health
echo.
if /i not "%1"=="run" pause
