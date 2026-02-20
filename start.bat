@echo off
echo ==========================================
echo  Sistema de Tanque - Brasal Refrigerantes
echo ==========================================
echo.

REM Verifica se Python esta instalado
py --version >nul 2>&1
if errorlevel 1 (
    python --version >nul 2>&1
    if errorlevel 1 (
        echo ERRO: Python nao foi encontrado!
        echo Por favor, instale Python 3.7+ de: https://python.org
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=python
    )
) else (
    set PYTHON_CMD=py
)

echo Python encontrado: 
%PYTHON_CMD% --version

echo.
echo Verificando dependencias...

REM Instala dependencias se nao estiverem instaladas
%PYTHON_CMD% -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo Instalando Streamlit...
    %PYTHON_CMD% -m pip install streamlit
)

%PYTHON_CMD% -c "import pandas" >nul 2>&1
if errorlevel 1 (
    echo Instalando Pandas...
    %PYTHON_CMD% -m pip install pandas
)

%PYTHON_CMD% -c "import plotly" >nul 2>&1
if errorlevel 1 (
    echo Instalando Plotly...
    %PYTHON_CMD% -m pip install plotly
)

echo.
echo Dependencias OK! Iniciando aplicacao...
echo.
echo Para parar o sistema, pressione Ctrl+C no terminal
echo O navegador abrira automaticamente em: http://localhost:8501
echo.

REM Inicia o aplicativo
%PYTHON_CMD% -m streamlit run app.py

pause