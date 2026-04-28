# 📁 ESTRUCTURA DEL PROYECTO

## Organización Professional

```
filtrosec/
│
├── 📚 DOCUMENTACIÓN (raíz)
│   ├── README.md                     ← Empezar aquí
│   ├── setup.py                      ← Configuración Python
│   ├── .gitignore                    ← Git ignore
│   └── main.py                       ← Script principal
│
├── 📖 docs/                          ← Documentación completa
│   ├── INDICE.md                     # Mapa de navegación
│   ├── INICIO_RAPIDO.md              # Guía de 3 pasos ⭐
│   ├── RESUMEN_EJECUTIVO.md          # Visión general
│   ├── README_COMPLETO.md            # Detalles técnicos
│   └── ENDPOINTS_API.md              # Referencia API
│
├── 🐍 src/                           ← Scripts y código
│   ├── __init__.py                   # Paquete Python
│   ├── analizar_equipos.py           # Core: análisis ⭐
│   ├── api_equipos.py                # Dashboard web ⭐
│   ├── split_by_secretaria_mejorado.py
│   ├── tabla_dinamica.py
│   ├── split_by_secretaria.py
│   ├── inspect_columns.py
│   ├── examinar_columnas.py
│   ├── create_venv.ps1
│   └── run_script.bat
│
├── 📊 data/                          ← Datos de entrada
│   └── PROCESADORES LISTOS.xlsx      # 821 equipos
│
├── 📤 output/                        ← Datos generados
│   ├── analisis.json                 # Análisis completo
│   ├── PROCESADORES_LISTOS_SEPARADO.xlsx
│   ├── tabla_dinamica_obsolescencia_so.xlsx
│   └── ...reportes...
│
├── ⚙️ config/                        ← Configuración
│   ├── requirements.txt              # Dependencias
│   └── ejecutar_analisis.bat         # Script legacy
│
├── .venv/                            ← Virtual environment
│   └── Scripts/
│       └── python.exe
│
└── 🚀 SCRIPTS INICIO (raíz)
    ├── ejecutar.bat                  ← Ejecutar desde raíz ⭐
    └── main.py                       ← Script Python principal
```

---

## 🚀 Cómo Empezar

### Opción 1: Más Fácil (Recomendada)
```bash
# Desde la raíz del proyecto
ejecutar.bat
```

### Opción 2: Script Python
```bash
python main.py
```

### Opción 3: Manual
```bash
.\.venv\Scripts\Activate.ps1
cd src
python analizar_equipos.py
python api_equipos.py
```

---

## 📁 Rutas Importantes

| Archivo | Ubicación | Propósito |
|---------|-----------|----------|
| Archivo de entrada | `data/PROCESADORES LISTOS.xlsx` | 821 equipos |
| Análisis | `output/analisis.json` | Datos procesados |
| API | `src/api_equipos.py` | Dashboard web |
| Config | `config/requirements.txt` | Dependencias |
| Docs | `docs/INICIO_RAPIDO.md` | Guía rápida |

---

## ✅ Checklist

- ✅ Estructura profesional creada
- ✅ Documentación completa organizada
- ✅ Scripts actualizados con rutas correctas
- ✅ Scripts de inicio en raíz
- ✅ .gitignore configurado
- ✅ setup.py para instalación

---

## 📞 Próximos Pasos

1. Leer: `README.md`
2. Ejecutar: `ejecutar.bat`
3. Acceder: http://localhost:8000
4. Explorar reportes

---

**¡Proyecto completamente organizado y profesional! 🎉**
