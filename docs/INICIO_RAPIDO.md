# 🚀 INICIO RÁPIDO

## ¿Qué es este sistema?

Sistema automático para analizar 821 equipos informáticos, clasificarlos por subsecretaría y generar reportes indicando:
- ❌ **Equipos a dar de baja** (Windows < 10 o no funcionales)
- ⚡ **Equipos a repontenciar con Windows 11** (i5-7500T y i5-6500T funcionales)
- ⚠️ **Equipos antiguos no potenciables** (muy viejos pero funcionales)
- ✅ **Equipos sin cambios** (Windows 11 + funcionales)

---

## ⚡ Inicio en 3 Pasos

### 1️⃣ Ejecutar Automáticamente
```
Doble-click en: ejecutar_analisis.bat
```
Esto:
- Instala dependencias automáticamente
- Analiza todos los equipos
- Inicia la API web en http://localhost:8000

### 2️⃣ Abrir Dashboard
```
http://localhost:8000
```
Verás:
- 6 KPIs principales en tarjetas coloridas
- Menú con acceso a todos los reportes
- Botón para descargar JSON completo

### 3️⃣ Explorar Reportes
- **Dar de Baja**: 97 equipos clasificados por subsecretaría
- **Repontenciar**: 207 equipos listos para Windows 11
- **Antiguos**: 24 equipos funcionales pero no modernizables
- **Sin Cambios**: 206 equipos óptimos

---

## 📊 KPIs que Verás

| Métrica | Valor |
|---------|-------|
| Total Equipos | 821 |
| A Dar de Baja | 97 |
| A Repontenciar | 207 |
| Windows 11 Posible | 207 |
| Sin Cambios | 206 |
| Antiguos No Potenciables | 24 |

---

## 📋 Cada Tabla Incluye

Para **cada subsecretaría**, encontrarás:
- ✓ Placa (ID equipo)
- ✓ Procesador (CPU)
- ✓ Sistema Operativo actual
- ✓ Usabilidad (estado)
- ✓ Responsable/Usuario
- ✓ Ubicación
- ✓ Fecha de registro
- ✓ Información adicional completa

---

## 🔧 Solución de Problemas

### Problema: "Puerto 8000 en uso"
El puerto está ocupado. Ir a terminal y escribir:
```
python api_equipos.py
```
Se ejecutará en diferente puerto.

### Problema: Módulos no encontrados
```
pip install -r requirements.txt
```

### Problema: Archivo Excel no se encuentra
- Verificar que `PROCESADORES LISTOS.xlsx` esté en la carpeta
- No renombrar el archivo

---

## 📂 Archivos Generados

| Archivo | Descripción |
|---------|-------------|
| `analisis.json` | Datos completos del análisis (descargable desde API) |
| `PROCESADORES_LISTOS_SEPARADO.xlsx` | Excel con hojas por secretaría + pivotes |

---

## 🎯 Casos de Uso

### Para Gerencia
Ir a Dashboard y ver KPIs principales para reportes ejecutivos

### Para TI
Descargar JSON desde `/api/json` para análisis detallado

### Para Subsecretarías
Ver tabla de equipos de su área:
1. Ir a Dashboard
2. Click en "Equipos a Dar de Baja" / "Repontenciar" / etc.
3. Buscar su subsecretaría en la página

---

## 💾 Exportar Datos

### Opción 1: JSON Completo
```
Dashboard → Descargar JSON
```

### Opción 2: Excel Separado por Secretaría
Ejecutar en terminal:
```
python split_by_secretaria_mejorado.py
```
Genera: `PROCESADORES_LISTOS_SEPARADO.xlsx`

---

## ❓ Preguntas Frecuentes

**¿Cuánto tiempo tarda en ejecutarse?**
- Análisis: < 5 segundos
- API: Inicia instantáneamente
- Reportes: Se cargan al instante

**¿Puedo modificar los criterios?**
Sí, editar `analizar_equipos.py`:
- Línea ~80: Procesadores objetivo
- Línea ~90: Procesadores antiguos
- Línea ~130-150: Lógica de validación

**¿Dónde guarda los reportes?**
- Datos: `analisis.json` (descargable desde API)
- Web: Se ve en el navegador
- Excel: `PROCESADORES_LISTOS_SEPARADO.xlsx`

**¿Qué sucede si cierro el navegador?**
Vuelve a entrar a `http://localhost:8000` - los datos se mantienen

---

## 📞 Soporte Rápido

1. Revisar que `PROCESADORES LISTOS.xlsx` exista
2. Reinstalar dependencias: `pip install -r requirements.txt`
3. Limpiar y reejecutar: Cerrar terminal y ejecutar `.bat` de nuevo

---

**¡Listo! Ya puedes usar el sistema completo** ✅

Para documentación completa, ver: `README_COMPLETO.md`
