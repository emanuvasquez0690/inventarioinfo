@echo off
REM Script de automatización para el análisis de equipos

setlocal enabledelayedexpansion

echo.
echo ========================================
echo   SISTEMA DE ANALISIS DE EQUIPOS
echo ========================================
echo.

REM Verificar si el venv está activado
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: No se encontró el venv en .venv\Scripts\
    echo Por favor, crear el venv primero:
    echo   python -m venv .venv
    pause
    exit /b 1
)

REM Activar venv
call .venv\Scripts\activate.bat

echo [1/4] Activando ambiente virtual...
echo ✓ Venv activado

REM Instalar dependencias
echo.
echo [2/4] Instalando dependencias...
pip install -q fastapi uvicorn starlette
echo ✓ Dependencias instaladas

REM Ejecutar análisis
echo.
echo [3/4] Generando análisis de equipos...
python analizar_equipos.py
if !errorlevel! neq 0 (
    echo ERROR en el análisis
    pause
    exit /b 1
)
echo ✓ Análisis completado

REM Iniciar API
echo.
echo [4/4] Iniciando servidor FastAPI...
echo.
echo ========================================
echo ✓ API INICIADA
echo ========================================
echo.
echo Abre tu navegador en:
echo   http://localhost:8000
echo.
echo KPIs disponibles:
echo   - Dashboard interactivo
echo   - Equipos a dar de baja
echo   - Equipos a repontenciar
echo   - Equipos antiguos
echo   - Equipos sin cambios
echo.
echo Presiona Ctrl+C para detener el servidor
echo.
echo ========================================
echo.

python api_equipos.py

pause
