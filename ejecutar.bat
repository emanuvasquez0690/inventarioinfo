@echo off
REM Script para ejecutar el análisis y la API
REM Uso desde raíz: ejecutar.bat [análisis|api|ambos]

setlocal enabledelayedexpansion

if "%1"=="" (
    set ACCION=ambos
) else (
    set ACCION=%1
)

REM Activar ambiente virtual
echo.
echo ========================================
echo   SISTEMA DE ANALISIS DE EQUIPOS v1.0
echo ========================================
echo.

if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment no encontrado
    echo Crear con: python -m venv .venv
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat

REM Instalar dependencias si es necesario
echo [*] Verificando dependencias...
pip install -q fastapi uvicorn starlette 2>nul

if "%ACCION%"=="análisis" goto ANALISIS
if "%ACCION%"=="analisis" goto ANALISIS
if "%ACCION%"=="api" goto API
if "%ACCION%"=="ambos" goto AMBOS

echo Acción desconocida: %ACCION%
echo Uso: ejecutar.bat [análisis^|api^|ambos]
exit /b 1

:ANALISIS
echo.
echo [1/1] Ejecutando análisis...
cd src
python analizar_equipos.py
cd ..
goto FIN

:API
echo.
echo [1/1] Iniciando API...
cd src
python api_equipos.py
cd ..
goto FIN

:AMBOS
echo.
echo [1/2] Ejecutando análisis...
cd src
python analizar_equipos.py
echo.
echo [2/2] Iniciando API...
python api_equipos.py
cd ..
goto FIN

:FIN
pause
