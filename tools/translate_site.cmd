@echo off
rem Translates the ServMod website with the local Ollama model (qwen2.5:14b).
rem   translate_site.cmd              all six languages (about 15-20 min per language on the RTX 3060)
rem   translate_site.cmd pl           one language
rem   translate_site.cmd pl test      one language, only 40 segments (quick check)
rem Results: i18n\<lang>.json (the cache that goes to the repo) and i18n_out\<lang>\ (preview pages).
cd /d "%~dp0"
if "%OLLAMA_MODEL%"=="" set "OLLAMA_MODEL=gemma3:27b"
ollama list | findstr /i /c:"%OLLAMA_MODEL%" >nul || (echo Model %OLLAMA_MODEL% is missing. Run: ollama pull %OLLAMA_MODEL% & pause & exit /b 1)
curl -s http://127.0.0.1:11434/api/tags >nul 2>&1 || (echo Ollama does not answer on port 11434. Start Ollama first. & pause & exit /b 1)
set "L=%~1"
if "%L%"=="" set "L=pl,de,es,pt,fr,it"
if /i "%~2"=="test" (python translate_site.py --lang %L% --limit 40 --serve) else (python translate_site.py --lang %L% --serve)
pause
