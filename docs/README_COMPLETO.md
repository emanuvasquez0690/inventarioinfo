# 📊 Sistema de Análisis de Equipos por Subsecretaría

Sistema integral para analizar, filtrar y reportar el estado de equipos informáticos por subsecretaría, aplicando criterios específicos de modernización y baja.

---

## 🎯 Objetivos

1. **Consolidar equipos por subsecretaría** con análisis detallado
2. **Aplicar validaciones automáticas** para:
   - Identificar equipos a dar de baja
   - Identificar equipos a repontenciar con Windows 11
   - Identificar equipos antiguos funcionales no potenciables
   - Identificar equipos que no requieren cambios
3. **Generar reporte web interactivo** con FastAPI
4. **Presentar KPIs consolidados** y tablas dinámicas por subsecretaría

---

## 📋 Criterios de Validación

### ❌ Equipos a BAJA
- Windows < 10 (Windows 7, 8, etc.)
- Usabilidad = "Obsoleto"
- Usabilidad = "No Funcional"

### ⚡ Equipos a REPONTENCIAR con Windows 11
- Procesador: Intel Core i5-7500T o Intel Core i5-6500T
- Usabilidad: Funcional
- Acción: Montar Windows 11

### ⚠️ Equipos ANTIGUOS funcionales NO potenciables
- Procesadores muy antiguos (i3, i5-2xxx, i5-3xxx, Pentium, etc.)
- Usabilidad: Funcional
- Observación: No se pueden modernizar significativamente

### ✅ Equipos SIN CAMBIOS necesarios
- Sistema Operativo: Windows 11
- Usabilidad: Funcional
- Estado: Óptimo, mantener

---

## 🏗️ Estructura del Proyecto

```
filtrosec/
├── PROCESADORES LISTOS.xlsx          # Archivo original de datos
├── analizar_equipos.py               # Script de análisis
├── api_equipos.py                    # API FastAPI para visualización
├── analisis.json                     # Datos de análisis generados
├── split_by_secretaria_mejorado.py   # Script para separar por secretaría
├── requirements.txt                  # Dependencias del proyecto
└── README.md                         # Este archivo
```

---

## 🚀 Cómo Ejecutar

### 1️⃣ Instalar Dependencias

```powershell
# Activar venv si no está activado
.\.venv\Scripts\Activate.ps1

# Instalar requisitos
pip install -r requirements.txt
```

### 2️⃣ Generar Análisis

```powershell
# Ejecutar análisis de equipos
python analizar_equipos.py

# Esto genera: analisis.json con todos los datos procesados
```

### 3️⃣ Ejecutar API

```powershell
# Iniciar servidor FastAPI
python api_equipos.py

# Se abrirá automáticamente en: http://localhost:8000
```

### 4️⃣ (Opcional) Generar Excel Separado por Secretaría

```powershell
python split_by_secretaria_mejorado.py

# Genera: PROCESADORES_LISTOS_SEPARADO.xlsx
# 18 hojas, una por secretaría + tabla pivote
```

---

## 📊 KPIs Principales

Accesibles desde el Dashboard:

| KPI | Descripción |
|-----|-------------|
| **Total de Equipos** | 821 equipos procesados |
| **Equipos a Dar de Baja** | 97 equipos (Windows < 10 o No Funcionales) |
| **Equipos a Repontenciar** | 207 equipos (i5-7500T / i5-6500T + Funcionales) |
| **Windows 11 Posible** | 207 equipos |
| **Sin Cambios Necesarios** | 206 equipos (Windows 11 + Funcionales) |
| **Antiguos No Potenciables** | 24 equipos |

---

## 🌐 Endpoints de la API

### Dashboard Principal
**GET** `/`
- Dashboard interactivo con KPIs
- Menú de navegación a todos los reportes
- Estadísticas por subsecretaría

### Reportes HTML
| Endpoint | Descripción |
|----------|-------------|
| `GET /report/baja` | Tabla de equipos a dar de baja por subsecretaría |
| `GET /report/repontenciar` | Tabla de equipos a repontenciar con Windows 11 |
| `GET /report/antiguos` | Tabla de equipos antiguos no potenciables |
| `GET /report/sin-cambios` | Tabla de equipos sin cambios necesarios |

### APIs JSON
| Endpoint | Descripción |
|----------|-------------|
| `GET /api/kpis` | KPIs en formato JSON |
| `GET /api/json` | Análisis completo (descargar) |
| `GET /subsecretarias` | Lista de subsecretarías |

---

## 📥 Datos en Cada Tabla

Cada tabla incluye **información completa** del equipo:

1. **Placa** - Identificador único
2. **Procesador** - Modelo de CPU
3. **RAM** - Memoria instalada
4. **Almacenamiento** - Capacidad de disco
5. **Sistema Operativo** - SO actual
6. **Usabilidad** - Estado operacional
7. **Subsecretaría** - Dependencia responsable
8. **Responsable** - Persona asignada
9. **Fecha de Registro** - Cuándo se registró
10. ... y más columnas adicionales

---

## 🔍 Ejemplo de Análisis

### Subsecretaría: "Financiera"

#### 📋 Equipos a Dar de Baja (5)
- Placa: PC-001, Procesador: Intel i3, SO: Windows 7, Razón: Windows < 10
- Placa: PC-002, Procesador: Intel i5, SO: Windows 8, Razón: Windows < 10
- ...

#### ⚡ Equipos a Repontenciar (8)
- Placa: PC-100, Procesador: Intel Core i5-7500T, SO: Windows 10, Acción: Instalar Windows 11
- Placa: PC-101, Procesador: Intel Core i5-6500T, SO: Windows 10, Acción: Instalar Windows 11
- ...

#### ⚠️ Equipos Antiguos Funcionales (2)
- Placa: PC-200, Procesador: Intel Pentium, SO: Windows 10, Obs: Procesador muy antiguo
- ...

#### ✅ Equipos Sin Cambios (5)
- Placa: PC-300, Procesador: Intel i7-10700K, SO: Windows 11, Estado: Óptimo

---

## 💾 Archivo de Análisis (analisis.json)

```json
{
  "kpis": {
    "total_equipos": 821,
    "total_repontenciar": 207,
    "total_baja": 97,
    "total_windows11_posible": 207,
    "total_sin_cambios": 206,
    "total_antiguos_no_potenciables": 24
  },
  "categorias": {
    "dar_baja": {
      "Subsecretaría A": [...],
      "Subsecretaría B": [...]
    },
    "repontenciar_w11": {...},
    "antiguos_funcionales": {...},
    "sin_cambios": {...}
  }
}
```

---

## ⚙️ Configuración

### Procesadores Objetivo (Repontenciación)
```python
target_processors = [
    'intel core i5-7500t',
    'intel core i5-6500t',
]
```

### Procesadores Antiguos
```python
ancient_processors = [
    'intel core i3',
    'intel core i5-2',
    'intel core i5-3',
    'intel core i5-4',
    'intel pentium',
    'amd athlon',
]
```

**Para modificar:** editar `analizar_equipos.py` línea ~80

---

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'fastapi'"
```powershell
pip install -r requirements.txt
```

### Error: "Puerto 8000 ya está en uso"
```powershell
# Cambiar puerto en api_equipos.py línea final:
uvicorn.run(app, host="0.0.0.0", port=8001)  # ← Cambiar a otro puerto
```

### Error: "Archivo no encontrado"
- Asegurarse que `PROCESADORES LISTOS.xlsx` esté en el directorio
- Ejecutar scripts desde el directorio raíz del proyecto

---

## 📈 Próximas Mejoras Sugeridas

- [ ] Agregar gráficos interactivos (Chart.js)
- [ ] Exportar reportes a PDF
- [ ] Agregar filtros dinámicos por subsecretaría
- [ ] Integrar base de datos (PostgreSQL/MySQL)
- [ ] Automatizar ejecución periódica
- [ ] Enviar reportes por email
- [ ] Agregar autenticación de usuarios

---

## 📝 Licencia

Este proyecto es confidencial para uso interno.

---

## ✍️ Autor

Sistema de Análisis Automático de Equipos - 2026

**Última actualización:** Abril 2026

---

## 📞 Soporte

Para problemas o preguntas, contactar al administrador del sistema.
