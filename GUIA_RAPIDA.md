# 🚀 GUÍA RÁPIDA DE USO

## Estado Actual del Proyecto

✅ **Proyecto completamente organizado y funcional**

- Estructura profesional con 5 carpetas (docs/, src/, data/, output/, config/)
- Todos los scripts actualizado con rutas correctas
- Documentación completa en `docs/`
- Sistema de análisis de 821 equipos funcionando ✓

---

## 3 FORMAS DE EJECUTAR

### 1️⃣ **MÁS SIMPLE** (Recomendado)

Desde la carpeta raíz en PowerShell:

```powershell
# Ejecutar análisis + API
.\ejecutar.bat

# O solo análisis
.\ejecutar.bat análisis

# O solo API
.\ejecutar.bat api
```

### 2️⃣ **Script Python**

```bash
python main.py
```

### 3️⃣ **Manual - Paso a Paso**

```bash
# Abrir PowerShell en la raíz del proyecto

# Activar ambiente virtual
.\.venv\Scripts\Activate.ps1

# Ejecutar análisis
python src/analizar_equipos.py

# En otra ventana, ejecutar API
python src/api_equipos.py
```

---

## ✅ VALIDACIÓN DE INSTALACIÓN

```bash
# Verificar que el análisis generó el archivo
Get-Item output/analisis.json -Force

# Verificar estructura
Get-ChildItem
```

---

## 📊 ACCEDER AL DASHBOARD

Una vez que veas:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Abre en navegador:
**http://localhost:8000**

---

## 📁 ESTRUCTURA DE CARPETAS

```
filtrosec/
├── 📖 docs/                  → Documentación completa
├── 🐍 src/                   → Código Python
├── 📊 data/                  → Archivos de entrada
├── 📤 output/                → Resultados generados
├── ⚙️ config/                → Configuración
└── ejecutar.bat              → Script de inicio
```

---

## 🔍 EXPLORANDO LOS DATOS

### Dashboard Web
- **URL**: http://localhost:8000
- **KPIs**: Resumen de equipos
- **Reportes**: Por subsecretaría

### Archivos JSON
- **Ruta**: `output/analisis.json`
- **Contenido**: Datos completos procesados

### Documentación
- **Inicio rápido**: `docs/INICIO_RAPIDO.md`
- **API Reference**: `docs/ENDPOINTS_API.md`
- **Resumen ejecutivo**: `docs/RESUMEN_EJECUTIVO.md`

---

## ⚠️ SI ALGO FALLA

### Error: "No se encontró PROCESADORES LISTOS.xlsx"
```bash
# Verificar que el archivo existe
Get-Item data/PROCESADORES\ LISTOS.xlsx

# Si falta, copiar a: data/PROCESADORES LISTOS.xlsx
```

### Error: "Módulo fastapi no encontrado"
```bash
# Instalar dependencias
pip install fastapi uvicorn starlette
```

### Error: "Puerto 8000 ocupado"
```bash
# Buscar proceso en puerto 8000
netstat -ano | findstr :8000

# Cambiar puerto en src/api_equipos.py línea final
uvicorn.run(app, host="0.0.0.0", port=8001)
```

---

## 📞 INFORMACIÓN IMPORTANTE

**Última actualización**: Estructura profesional completada
**Python**: 3.14
**Virtual environment**: .venv/
**Dependencias**: fastapi, uvicorn, starlette (sin pandas/numpy)

---

## 🎯 PRÓXIMOS PASOS

1. ✅ Ejecutar: `.\ejecutar.bat`
2. ✅ Acceder: http://localhost:8000
3. ✅ Explorar reportes de cada subsecretaría
4. ✅ Revisar datos en output/analisis.json
5. ✅ Leer documentación en docs/

---

**¡Listo para usar! 🎉**
