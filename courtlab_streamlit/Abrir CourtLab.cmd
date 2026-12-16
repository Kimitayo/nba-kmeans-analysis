@echo off
setlocal
pushd "%~dp0"
set "PYTHON_COURT=%LOCALAPPDATA%\CourtLabNBA\venv\Scripts\python.exe"
if not exist "%PYTHON_COURT%" (
    echo Criando o ambiente do CourtLab...
    python -m venv "%LOCALAPPDATA%\CourtLabNBA\venv"
    if errorlevel 1 goto erro
)
"%PYTHON_COURT%" -c "import streamlit,plotly,pyarrow,numpy,pandas; assert streamlit.__version__=='1.54.0' and plotly.__version__=='6.5.0' and pandas.__version__=='2.3.3'" >nul 2>&1
if errorlevel 1 (
    echo Instalando as dependencias do painel...
    "%PYTHON_COURT%" -m pip install -r requirements.txt
    if errorlevel 1 goto erro
)
"%PYTHON_COURT%" -c "from urllib.request import urlopen; assert urlopen('http://127.0.0.1:8502/_stcore/health',timeout=1).read()==b'ok'" >nul 2>&1
if not errorlevel 1 (
    start "" "http://127.0.0.1:8502"
    goto fim
)
echo Mantenha esta janela aberta enquanto usa o CourtLab.
"%PYTHON_COURT%" -m streamlit run app.py --server.address=127.0.0.1 --server.port=8502 --server.headless=false --browser.serverAddress=127.0.0.1 --browser.gatherUsageStats=false
if not errorlevel 1 goto fim
:erro
echo Nao foi possivel iniciar. Confira o Python 3.12 e as instrucoes em README.md.
pause
:fim
popd
endlocal

