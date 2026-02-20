@echo off
echo ==========================================
echo  Instalador - Sistema de Tanque Brasal
echo ==========================================
echo.

REM Detecta comando Python
py --version >nul 2>&1
if errorlevel 1 (
    python --version >nul 2>&1
    if errorlevel 1 (
        echo ERRO: Python nao encontrado!
        echo Baixe e instale Python de: https://python.org
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=python
    )
) else (
    set PYTHON_CMD=py
)

echo Python encontrado!
%PYTHON_CMD% --version
echo.

echo Instalando dependencias do projeto...
%PYTHON_CMD% -m pip install -r requirements.txt

echo.
echo ==========================================
echo  Instalacao concluida!
echo ========================================== 
echo Para executar o sistema, use: start.bat
echo.
pause