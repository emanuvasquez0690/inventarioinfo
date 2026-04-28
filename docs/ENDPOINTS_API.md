# 🌐 Guía Rápida de Endpoints API

**Base URL:** `http://localhost:8000`

---

## 📊 Endpoints Principales

### Dashboard
```
GET /
```
- **Descripción:** Dashboard principal interactivo
- **Retorna:** HTML con KPIs y menú
- **Acceso:** Abrir en navegador

---

### Reportes HTML

#### 1. Equipos a Dar de Baja
```
GET /report/baja
```
- **Contenido:** 97 equipos clasificados por subsecretaría
- **Razones:** Windows < 10 o Usabilidad no adecuada
- **Filtrado:** Por subsecretaría

#### 2. Equipos a Repontenciar
```
GET /report/repontenciar
```
- **Contenido:** 207 equipos con i5-7500T o i5-6500T
- **Acción:** Instalar Windows 11
- **Filtrado:** Por subsecretaría

#### 3. Equipos Antiguos No Potenciables
```
GET /report/antiguos
```
- **Contenido:** 24 equipos funcionales pero muy antiguos
- **Procesadores:** Pentium, i3, i5-2xxx, etc.
- **Nota:** Requiere evaluación manual

#### 4. Equipos Sin Cambios Necesarios
```
GET /report/sin-cambios
```
- **Contenido:** 206 equipos en estado óptimo
- **Criterios:** Windows 11 + Funcionales
- **Acción:** Mantener como están

---

## 📥 Endpoints JSON

### KPIs Consolidados
```
GET /api/kpis
```

**Response:**
```json
{
  "total_equipos": 821,
  "total_repontenciar": 207,
  "total_baja": 97,
  "total_windows11_posible": 207,
  "total_sin_cambios": 206,
  "total_antiguos_no_potenciables": 24
}
```

---

### Análisis Completo (Descargar)
```
GET /api/json
```

**Response:**
```json
{
  "kpis": { ... },
  "headers": ["Placa", "Procesador", ...],
  "categorias": {
    "dar_baja": { ... },
    "repontenciar_w11": { ... },
    "antiguos_funcionales": { ... },
    "sin_cambios": { ... }
  }
}
```

---

### Lista de Subsecretarías
```
GET /subsecretarias
```

**Response:**
```json
[
  "Financiera",
  "Tecnología",
  "Recursos Humanos",
  ...
]
```

---

## 🔗 URLs Rápidas

| Descripción | URL |
|-------------|-----|
| Dashboard | http://localhost:8000 |
| Baja | http://localhost:8000/report/baja |
| Repontenciar | http://localhost:8000/report/repontenciar |
| Antiguos | http://localhost:8000/report/antiguos |
| Sin Cambios | http://localhost:8000/report/sin-cambios |
| KPIs JSON | http://localhost:8000/api/kpis |
| Datos Completos | http://localhost:8000/api/json |
| Subsecretarías | http://localhost:8000/subsecretarias |

---

## 📱 Cómo Usar en Aplicaciones

### JavaScript
```javascript
// Obtener KPIs
fetch('http://localhost:8000/api/kpis')
  .then(r => r.json())
  .then(data => console.log(data));

// Obtener lista de subsecretarías
fetch('http://localhost:8000/subsecretarias')
  .then(r => r.json())
  .then(subsecs => console.log(subsecs));

// Descargar análisis completo
fetch('http://localhost:8000/api/json')
  .then(r => r.json())
  .then(analysis => {
    // Procesar análisis
    console.log(analysis.categorias);
  });
```

### Python
```python
import requests

# KPIs
response = requests.get('http://localhost:8000/api/kpis')
kpis = response.json()
print(kpis)

# Análisis completo
response = requests.get('http://localhost:8000/api/json')
analysis = response.json()
print(analysis['kpis'])
```

### cURL
```bash
# Obtener KPIs
curl http://localhost:8000/api/kpis

# Descargar análisis
curl http://localhost:8000/api/json > analisis.json

# Obtener subsecretarías
curl http://localhost:8000/subsecretarias
```

---

## 🔄 Estructura de Datos

### Equipo en Categoría de Baja
```json
{
  "placa": "PC-001",
  "procesador": "Intel i3",
  "so": "Windows 7",
  "usabilidad": "Funcional",
  "razon": "Windows 7 (< 10)",
  "row": [...]  // Array con todas las 35 columnas
}
```

### Equipo en Categoría Repontenciar
```json
{
  "placa": "PC-100",
  "procesador": "Intel Core i5-7500T",
  "so": "Windows 10",
  "usabilidad": "Funcional",
  "accion": "Repontenciar con Windows 11",
  "row": [...]
}
```

---

## 🌍 Integración con Otras Herramientas

### Power BI
```
Obtener datos de: http://localhost:8000/api/json
```

### Tableau
```
Fuente: JSON de API
URL: http://localhost:8000/api/json
```

### Excel
```
Datos → Desde Web
URL: http://localhost:8000/api/json
```

### Google Sheets
```
=IMPORTDATA("http://localhost:8000/api/json")
```

---

## ⚠️ Limitaciones

- API disponible solo en **localhost** (no remotamente por defecto)
- Máximo 50 equipos por tabla HTML (ver fuente para más)
- JSON sin paginación (descarga completo)

---

## 🔧 Modificar Puertos

**En caso de que 8000 esté en uso:**

Editar última línea de `api_equipos.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # ← Cambiar puerto
```

Luego acceder a: `http://localhost:8001`

---

## 📚 Documentación Relacionada

- Ver: `INICIO_RAPIDO.md` para empezar
- Ver: `README_COMPLETO.md` para detalles completos
- Ver: `RESUMEN_EJECUTIVO.md` para visión general

---

**Última actualización:** Abril 2026
