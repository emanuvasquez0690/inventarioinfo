# 🏗️ Sistema de Análisis de Equipos por Subsecretaría

**Sistema integral de análisis, clasificación y reportes de equipos informáticos por subsecretaría.**

---

## 📋 Descripción

Sistema automatizado que procesa 821 equipos informáticos aplicando criterios específicos de modernización:
- Identificar equipos a dar de baja (Windows < 10 o no funcionales)
- Detectar equipos a repontenciar con Windows 11 (i5-7500T/i5-6500T)
- Catalogar equipos antiguos no potenciables
- Confirmar equipos sin cambios necesarios
- Generar reportes web interactivo por subsecretaría

---

## 🚀 Quick Start

### Opción 1: Automatizada (Recomendada) ⭐
```bash
# Desde la raíz del proyecto
.\ejecutar.bat
```

### Opción 2: Script Python
```bash
python main.py
```

### Opción 3: Manual
```bash
# Activar ambiente virtual
.\.venv\Scripts\Activate.ps1

# Ejecutar análisis (si es la primera vez)
python src/analizar_equipos.py

# Iniciar API (en otra ventana)
python src/api_equipos.py
```

**Acceder a**: http://localhost:8001

---

## 🎯 Características Principales

### ✅ Filtros por Subsecretaría
- **54 subsecretarías identificadas**
- Cada equipo está asociado a su dependencia
- Reportes filtrados por subsecretaría
- Identificación clara de responsabilidades

### 📊 Dashboard Interactivo
- Vista general de KPIs
- Selector de subsecretarías por tarjetas
- Estadísticas por dependencia
- Tablas con información completa de equipos

### 🗂️ Análisis Detallado
- 821 equipos procesados
- 207 a repontenciar con Windows 11
- 97 a dar de baja
- 206 sin cambios necesarios
- 24 antiguos no potenciables

---

## 📁 Estructura del Proyecto

```
filtrosec/
├── 📚 docs/                          # Documentación
│   ├── INDICE.md                     # Mapa de navegación
│   ├── INICIO_RAPIDO.md              # 3 pasos para empezar
│   ├── RESUMEN_EJECUTIVO.md          # Visión general
│   ├── README_COMPLETO.md            # Documentación técnica
│   └── ENDPOINTS_API.md              # Referencia de API
│
├── 🐍 src/                           # Scripts
│   ├── analizar_equipos.py           # Core: análisis automático
│   ├── api_equipos.py                # Dashboard FastAPI
│   ├── split_by_secretaria_mejorado.py
│   └── ...otros scripts...
│
├── 📊 data/                          # Datos de entrada
│   └── PROCESADORES LISTOS.xlsx      # 821 equipos
│
├── 📤 output/                        # Datos de salida
│   ├── analisis.json                 # Análisis completo
│   ├── PROCESADORES_LISTOS_SEPARADO.xlsx
│   └── ...reportes...
│
├── ⚙️ config/                        # Configuración
│   ├── requirements.txt              # Dependencias
│   └── ejecutar_analisis.bat         # Script de inicio
│
├── .venv/                            # Virtual environment
└── .gitignore                        # Git ignore

```

---

## 📊 KPIs Principales

| Métrica | Valor |
|---------|-------|
| Total de Equipos | 821 |
| A Dar de Baja | 97 ❌ |
| A Repontenciar | 207 ⚡ |
| Sin Cambios | 206 ✅ |
| Antiguos No Potenciables | 24 ⚠️ |

---

## 🌐 Dashboard Web

**Acceso:** http://localhost:8000

### Secciones disponibles:
1. **Dashboard** - KPIs consolidados
2. **Equipos a Baja** - 97 equipos clasificados
3. **Repontenciar** - 207 equipos Windows 11
4. **Antiguos** - 24 equipos no modernizables
5. **Sin Cambios** - 206 equipos óptimos
6. **Descargar JSON** - Análisis completo

---

## 📖 Documentación

### Empezar
- **`docs/INICIO_RAPIDO.md`** - Guía de 3 pasos
- **`docs/INDICE.md`** - Navegación completa

### Detalles Técnicos
- **`docs/README_COMPLETO.md`** - Documentación técnica
- **`docs/ENDPOINTS_API.md`** - API Reference

### Resumen
- **`docs/RESUMEN_EJECUTIVO.md`** - Visión ejecutiva

---

## 🔧 Requisitos

- Python 3.14+
- FastAPI
- Uvicorn
- (Ver `config/requirements.txt`)

---

## 📦 Instalación

```bash
# 1. Clonar/descargar repositorio
cd filtrosec

# 2. Crear entorno virtual (si no existe)
python -m venv .venv

# 3. Activar entorno
.\.venv\Scripts\Activate.ps1

# 4. Instalar dependencias
pip install -r config/requirements.txt

# 5. Ejecutar
python src/analizar_equipos.py
python src/api_equipos.py
```

---

## 🎯 Casos de Uso

### Reportar KPIs a Gerencia
1. Abrir Dashboard
2. Screenshot de tarjetas KPI
3. Compartir ✓

### Obtener Equipos de una Subsecretaría
1. Dashboard → "Equipos a Baja"
2. Buscar subsecretaría
3. Descargar ✓

### Exportar para Análisis Externo
1. Dashboard → "Descargar JSON"
2. Procesar con herramienta preferida
3. ¡Listo! ✓

---

## 🔗 Enlaces Rápidos

| Recurso | Ubicación |
|---------|-----------|
| Dashboard | http://localhost:8000 |
| KPIs JSON | http://localhost:8000/api/kpis |
| Datos Completos | http://localhost:8000/api/json |
| Documentación | `docs/` |
| Scripts | `src/` |
| Datos | `data/` y `output/` |

---

## 📝 Criterios de Validación

✅ **Windows < 10** → Baja  
✅ **Obsoleto/No Funcional** → Baja  
✅ **Intel i5-7500T/6500T + Funcional** → Repontenciar W11  
✅ **Procesadores antiguos + Funcional** → Mostrar aparte  
✅ **Windows 11 + Funcional** → Sin cambios  

---

## 🛠️ Desarrollo

### Cambiar criterios de validación
Editar: `src/analizar_equipos.py` (línea ~80)

### Cambiar puerto API
Editar: `src/api_equipos.py` (última línea)

### Generar Excel por secretaría
```bash
python src/split_by_secretaria_mejorado.py
```

---

## 📞 Soporte

Para preguntas o problemas:
1. Revisar `docs/INICIO_RAPIDO.md`
2. Verificar `docs/README_COMPLETO.md`
3. Consultar documentación técnica

---

## 📅 Versionado

- **v1.0** - Abril 2026 - Versión inicial completa

---

## ✅ Status

- ✅ Análisis funcionando
- ✅ Dashboard web activo
- ✅ Reportes por subsecretaría
- ✅ Documentación completa
- ✅ API REST operativa
- ✅ Datos exportables

---

## 🎓 Siguientes Pasos

1. **Hoy:** Ejecutar `ejecutar_analisis.bat`
2. **Esta semana:** Explorar reportes y subsecretarías
3. **Próximo:** Compartir KPIs con gerencia

---

**¡Estructura profesional lista para usar! 🚀**

Para iniciar: `cd config && ejecutar_analisis.bat`

---

*Última actualización: Abril 2026*
