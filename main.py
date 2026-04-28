#!/usr/bin/env python3
"""
Script principal para ejecutar el análisis y la API
Uso: python main.py [análisis|api|ambos]
"""

import subprocess
import sys
import os
from pathlib import Path

def get_project_root():
    """Obtener ruta raíz del proyecto"""
    return Path(__file__).parent.absolute()

def run_analysis():
    """Ejecutar análisis"""
    print("\n" + "="*60)
    print("   EJECUTANDO ANÁLISIS DE EQUIPOS")
    print("="*60 + "\n")
    
    root = get_project_root()
    script = root / "src" / "analizar_equipos.py"
    
    result = subprocess.run([sys.executable, str(script)], cwd=root / "src")
    return result.returncode == 0

def run_api():
    """Ejecutar API"""
    print("\n" + "="*60)
    print("   INICIANDO API FASTAPI")
    print("="*60 + "\n")
    
    root = get_project_root()
    script = root / "src" / "api_equipos.py"
    
    result = subprocess.run([sys.executable, str(script)], cwd=root / "src")
    return result.returncode == 0

def main():
    if len(sys.argv) > 1:
        accion = sys.argv[1].lower()
    else:
        accion = "ambos"
    
    if accion == "análisis" or accion == "analisis":
        success = run_analysis()
    elif accion == "api":
        success = run_api()
    elif accion == "ambos":
        success = run_analysis()
        if success:
            success = run_api()
    else:
        print(f"Acción desconocida: {accion}")
        print("Uso: python main.py [análisis|api|ambos]")
        sys.exit(1)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
