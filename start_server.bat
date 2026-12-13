@echo off
rem Starts the local AI Director. Everything it creates stays inside this AAACutscene folder.
cd /d "%~dp0ai_director_server"

where ollama >nul 2>nul
if errorlevel 1 (
  echo Ollama is not installed. Get it from https://ollama.com/download then run this again.
  pause
  exit /b 1
)
ollama list | findstr /i "qwen3.5:122b-a10b-q4_K_M" >nul
if errorlevel 1 (
  echo Downloading the model qwen3.5:122b-a10b-q4_K_M ^(about 81 GB, one time only^)...
  ollama pull qwen3.5:122b-a10b-q4_K_M
)

rem Python 3.12 is used on purpose: the voice engine (onnxruntime) has no builds for the newest Python yet.
if not exist .venv312 (
  echo Setting up Python environment ^(one time only^)...
  py -3.12 -m venv .venv312
  if errorlevel 1 (
    echo Python 3.12 was not found, using the default Python. The voice may not work with it.
    py -3 -m venv .venv312
    if errorlevel 1 (
      echo Python 3.10+ was not found. Install it from https://www.python.org/downloads/ then run this again.
      pause
      exit /b 1
    )
  )
)
call .venv312\Scripts\activate.bat
pip install -q -r requirements.txt

echo.
echo AI Director running on http://127.0.0.1:8765  ^(close this window to stop it^)
python ai_director.py
pause
