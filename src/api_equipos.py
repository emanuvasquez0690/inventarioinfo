"""
FastAPI para presentar análisis de equipos por subsecretaría
Endpoints:
- GET / - Dashboard KPIs
- GET /subsecretarias - Lista de subsecretarías
- GET /subsecretaria/{nombre} - Detalle por subsecretaría
- GET /baja/{subsec} - Equipos a dar de baja
- GET /repontenciar/{subsec} - Equipos a repontenciar
- GET /antiguos/{subsec} - Equipos antiguos no potenciables
- GET /sin_cambios/{subsec} - Equipos sin cambios necesarios
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import json
import uvicorn

app = FastAPI(
    title="Análisis de Equipos por Subsecretaría",
    description="Informe de equipos a repontenciar, dar de baja y sin cambios"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cargar análisis
script_dir = Path(__file__).parent
project_root = script_dir.parent
analysis_file = project_root / 'output' / 'analisis.json'

try:
    with open(str(analysis_file), 'r', encoding='utf-8') as f:
        analysis = json.load(f)
except FileNotFoundError:
    print(f"ERROR: No se encontró {analysis_file}")
    print("Ejecutar primero: python analizar_equipos.py")
    raise

kpis = analysis['kpis']
headers = analysis['headers']
categorias = analysis['categorias']

def crear_tabla_html(datos, titulo, columnas=None):
    """Crea tabla HTML a partir de datos"""
    if not datos:
        return f"<p style='color: gray;'>{titulo}: Sin registros</p>"
    
    html = f"<h3>{titulo}</h3>"
    html += "<table border='1' cellpadding='10' style='width:100%; border-collapse: collapse;'>"
    
    # Headers
    html += "<tr style='background-color: #f0f0f0;'>"
    if columnas:
        for col in columnas:
            html += f"<th>{col}</th>"
    else:
        # Usar primeras columnas clave
        for col in ['Placa', 'Procesador', 'Sistema Operativo', 'Usabilidad']:
            if col in headers:
                html += f"<th>{col}</th>"
    html += "</tr>"
    
    # Datos
    for registro in datos[:50]:  # Limitar a 50 registros por vista
        html += "<tr>"
        if isinstance(registro, dict) and 'row' in registro:
            fila = registro['row']
            for col in columnas or ['Placa', 'Procesador', 'Sistema Operativo', 'Usabilidad']:
                idx = headers.index(col) if col in headers else -1
                if idx >= 0 and idx < len(fila):
                    html += f"<td>{fila[idx]}</td>"
                else:
                    html += "<td>-</td>"
        html += "</tr>"
    
    html += "</table>"
    return html

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Dashboard principal con KPIs"""
    
    # Obtener lista de todas las subsecretarías
    todas_subsecs = set()
    for cat in categorias.values():
        todas_subsecs.update(cat.keys())
    todas_subsecs = sorted(list(todas_subsecs))
    
    subsecs_dropdown = ""
    for subsec in todas_subsecs:
        subsecs_dropdown += f"<option value='{subsec}'>{subsec}</option>\n"
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Dashboard - Análisis de Equipos</title>
        <style>
            * { margin: 0; padding: 0; }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                padding: 30px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
                text-align: center;
                font-size: 2.5em;
            }
            .subtitle {
                text-align: center;
                color: #666;
                font-size: 0.95em;
                margin-bottom: 30px;
            }
            .kpi-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-bottom: 40px;
            }
            .kpi-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 25px;
                border-radius: 10px;
                text-align: center;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                transition: transform 0.3s;
            }
            .kpi-card:hover {
                transform: translateY(-5px);
            }
            .kpi-value {
                font-size: 2.5em;
                font-weight: bold;
                margin: 10px 0;
            }
            .kpi-label {
                font-size: 0.9em;
                opacity: 0.9;
            }
            .menu {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-top: 30px;
            }
            .menu-btn {
                background: #667eea;
                color: white;
                padding: 15px;
                text-align: center;
                border-radius: 5px;
                cursor: pointer;
                transition: background 0.3s;
                text-decoration: none;
                font-weight: bold;
            }
            .menu-btn:hover {
                background: #764ba2;
            }
            .menu-btn.danger {
                background: #ff6b6b;
            }
            .menu-btn.danger:hover {
                background: #ff5252;
            }
            .menu-btn.success {
                background: #51cf66;
            }
            .menu-btn.success:hover {
                background: #40c057;
            }
            .stats-section {
                margin-top: 40px;
                padding-top: 30px;
                border-top: 2px solid #eee;
            }
            .stats-title {
                font-size: 1.3em;
                color: #333;
                margin-bottom: 20px;
                font-weight: bold;
            }
            .stat-item {
                padding: 10px;
                background: #f5f5f5;
                margin: 5px 0;
                border-left: 4px solid #667eea;
                border-radius: 3px;
            }
            .info-box {
                background: #e3f2fd;
                border-left: 4px solid #2196F3;
                padding: 15px;
                margin: 20px 0;
                border-radius: 3px;
                font-size: 0.95em;
                line-height: 1.6;
            }
            .info-box strong {
                color: #1976d2;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 Dashboard de Análisis de Equipos</h1>
            <p class="subtitle">Sistema de Clasificación de Equipos por Subsecretaría</p>
            
            <div class="info-box">
                <strong>📋 Descripción:</strong> Este dashboard analiza 821 equipos informáticos aplicando criterios de:
                modernización, baja, repontenciación con Windows 11, y equipos sin cambios necesarios.
                Todos los reportes están filtrados por subsecretaría con información completa de cada equipo.
            </div>
            
            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-label">Total de Equipos</div>
                    <div class="kpi-value">""" + str(kpis['total_equipos']) + """</div>
                </div>
                
                <div class="kpi-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                    <div class="kpi-label">Equipos a Dar de Baja</div>
                    <div class="kpi-value">""" + str(kpis['total_baja']) + """</div>
                </div>
                
                <div class="kpi-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                    <div class="kpi-label">Equipos a Repontenciar</div>
                    <div class="kpi-value">""" + str(kpis['total_repontenciar']) + """</div>
                </div>
                
                <div class="kpi-card" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
                    <div class="kpi-label">Windows 11 Posible</div>
                    <div class="kpi-value">""" + str(kpis['total_windows11_posible']) + """</div>
                </div>
                
                <div class="kpi-card" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
                    <div class="kpi-label">Sin Cambios Necesarios</div>
                    <div class="kpi-value">""" + str(kpis['total_sin_cambios']) + """</div>
                </div>
                
                <div class="kpi-card" style="background: linear-gradient(135deg, #30cfd0 0%, #330867 100%);">
                    <div class="kpi-label">Antiguos No Potenciables</div>
                    <div class="kpi-value">""" + str(kpis['total_antiguos_no_potenciables']) + """</div>
                </div>
            </div>
            
            <div class="stats-section">
                <div class="stats-title">📋 Resumen por Categoría</div>
                <div class="stat-item">
                    <strong>Subsecretarías con equipos a dar de baja:</strong> """ + str(len(categorias['dar_baja'])) + """
                </div>
                <div class="stat-item">
                    <strong>Subsecretarías con equipos a repontenciar:</strong> """ + str(len(categorias['repontenciar_w11'])) + """
                </div>
                <div class="stat-item">
                    <strong>Subsecretarías con equipos antiguos:</strong> """ + str(len(categorias['antiguos_funcionales'])) + """
                </div>
                <div class="stat-item">
                    <strong>Subsecretarías con equipos sin cambios:</strong> """ + str(len(categorias['sin_cambios'])) + """
                </div>
            </div>
            
            <div class="menu">
                <a href="/subsecretarias" class="menu-btn">🏢 Ver Todas las Subsecretarías</a>
                <a href="/subsecretarias/lista" class="menu-btn">📋 Reportes por Subsecretaría (JSON)</a>
                <a href="/report/baja" class="menu-btn danger">🗑️ Todos - Equipos a Dar de Baja</a>
                <a href="/report/repontenciar" class="menu-btn" style="background: #4facfe;">⚡ Todos - Repontenciar</a>
                <a href="/report/antiguos" class="menu-btn" style="background: #30cfd0;">⚠️ Todos - Antiguos No Potenciables</a>
                <a href="/report/sin-cambios" class="menu-btn success">✓ Todos - Sin Cambios</a>
                <a href="/api/json" class="menu-btn" style="background: #a8edea;">📥 Descargar JSON Completo</a>
            </div>
        </div>
    </body>
    </html>
    """
    return html

@app.get("/api/kpis", response_class=JSONResponse)
async def api_kpis():
    """KPIs en JSON"""
    return kpis

@app.get("/subsecretarias", response_class=HTMLResponse)
async def subsecretarias_view():
    """Vista de todas las subsecretarías con selector"""
    todas_subsecs = set()
    for cat in categorias.values():
        todas_subsecs.update(cat.keys())
    todas_subsecs = sorted(list(todas_subsecs))
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Subsecretarías - Análisis de Equipos</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                padding: 30px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            h1 {
                color: #333;
                text-align: center;
                margin-bottom: 30px;
            }
            .back-btn {
                display: inline-block;
                margin-bottom: 20px;
                padding: 10px 20px;
                background: #2196F3;
                color: white;
                text-decoration: none;
                border-radius: 3px;
                cursor: pointer;
                border: none;
                font-size: 1em;
            }
            .back-btn:hover {
                background: #1976d2;
            }
            .subsec-grid {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
                gap: 20px;
                margin-top: 20px;
            }
            .subsec-card {
                background: #f5f5f5;
                border-left: 4px solid #667eea;
                padding: 20px;
                border-radius: 5px;
                cursor: pointer;
                transition: all 0.3s;
            }
            .subsec-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                border-left-color: #764ba2;
            }
            .subsec-name {
                font-weight: bold;
                font-size: 1.1em;
                margin-bottom: 10px;
                color: #333;
            }
            .subsec-stats {
                font-size: 0.9em;
                color: #666;
            }
            .stat-line {
                display: flex;
                justify-content: space-between;
                padding: 5px 0;
                border-bottom: 1px solid #eee;
            }
            .stat-line:last-child {
                border-bottom: none;
            }
            .stat-label {
                color: #999;
            }
            .stat-value {
                font-weight: bold;
                color: #667eea;
            }
            .stat-value.danger {
                color: #d32f2f;
            }
            .stat-value.success {
                color: #4caf50;
            }
            .stat-value.warning {
                color: #ff9800;
            }
            .buttons {
                margin-top: 15px;
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 10px;
            }
            .btn {
                padding: 8px 12px;
                border: none;
                border-radius: 3px;
                cursor: pointer;
                text-decoration: none;
                font-size: 0.85em;
                text-align: center;
                transition: background 0.3s;
            }
            .btn-baja {
                background: #d32f2f;
                color: white;
            }
            .btn-baja:hover {
                background: #b71c1c;
            }
            .btn-repen {
                background: #4caf50;
                color: white;
            }
            .btn-repen:hover {
                background: #388e3c;
            }
            .btn-antiguos {
                background: #ff9800;
                color: white;
            }
            .btn-antiguos:hover {
                background: #f57c00;
            }
            .btn-sin {
                background: #2196F3;
                color: white;
            }
            .btn-sin:hover {
                background: #1976d2;
            }
            .total-stats {
                background: #e8f5e9;
                border-left: 4px solid #4caf50;
                padding: 20px;
                margin-bottom: 30px;
                border-radius: 5px;
            }
            .total-stats h2 {
                color: #2e7d32;
                margin-bottom: 10px;
            }
            .total-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
                gap: 15px;
            }
            .total-item {
                background: white;
                padding: 15px;
                border-radius: 3px;
                text-align: center;
            }
            .total-value {
                font-size: 2em;
                font-weight: bold;
                color: #667eea;
            }
            .total-label {
                font-size: 0.9em;
                color: #666;
                margin-top: 5px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            
            <h1>🏢 Subsecretarías y Dependencias</h1>
            
            <div class="total-stats">
                <h2>Resumen Total</h2>
                <div class="total-grid">
                    <div class="total-item">
                        <div class="total-label">Total Equipos</div>
                        <div class="total-value">""" + str(kpis['total_equipos']) + """</div>
                    </div>
                    <div class="total-item">
                        <div class="total-label">Dar de Baja</div>
                        <div class="total-value" style="color: #d32f2f;">""" + str(kpis['total_baja']) + """</div>
                    </div>
                    <div class="total-item">
                        <div class="total-label">Repontenciar</div>
                        <div class="total-value" style="color: #4caf50;">""" + str(kpis['total_repontenciar']) + """</div>
                    </div>
                    <div class="total-item">
                        <div class="total-label">Antiguos</div>
                        <div class="total-value" style="color: #ff9800;">""" + str(kpis['total_antiguos_no_potenciables']) + """</div>
                    </div>
                    <div class="total-item">
                        <div class="total-label">Sin Cambios</div>
                        <div class="total-value" style="color: #2196F3;">""" + str(kpis['total_sin_cambios']) + """</div>
                    </div>
                </div>
            </div>
            
            <h2 style="margin-top: 30px; margin-bottom: 20px; color: #333;">Detalles por Subsecretaría</h2>
            <div class="subsec-grid">
    """
    
    for subsec in todas_subsecs:
        baja = len(categorias['dar_baja'].get(subsec, []))
        repen = len(categorias['repontenciar_w11'].get(subsec, []))
        antiguos = len(categorias['antiguos_funcionales'].get(subsec, []))
        sin_cambios = len(categorias['sin_cambios'].get(subsec, []))
        total = baja + repen + antiguos + sin_cambios
        
        html += f"""
                <div class="subsec-card">
                    <div class="subsec-name">{subsec}</div>
                    <div class="subsec-stats">
                        <div class="stat-line">
                            <span class="stat-label">Total Equipos:</span>
                            <span class="stat-value">{total}</span>
                        </div>
                        <div class="stat-line">
                            <span class="stat-label">Dar de Baja:</span>
                            <span class="stat-value danger">{baja}</span>
                        </div>
                        <div class="stat-line">
                            <span class="stat-label">Repontenciar:</span>
                            <span class="stat-value success">{repen}</span>
                        </div>
                        <div class="stat-line">
                            <span class="stat-label">Antiguos:</span>
                            <span class="stat-value warning">{antiguos}</span>
                        </div>
                        <div class="stat-line">
                            <span class="stat-label">Sin Cambios:</span>
                            <span class="stat-value">{sin_cambios}</span>
                        </div>
                    </div>
                    <div class="buttons">
        """
        
        if baja > 0:
            html += f'<a href="/subsecretaria/{subsec.replace(" ", "%20")}/baja" class="btn btn-baja">Baja ({baja})</a>'
        else:
            html += '<span class="btn" style="background: #ccc; color: #999; cursor: default;">Sin baja</span>'
        
        if repen > 0:
            html += f'<a href="/subsecretaria/{subsec.replace(" ", "%20")}/repontenciar" class="btn btn-repen">Repon ({repen})</a>'
        else:
            html += '<span class="btn" style="background: #ccc; color: #999; cursor: default;">Sin repon</span>'
        
        if antiguos > 0:
            html += f'<a href="/subsecretaria/{subsec.replace(" ", "%20")}/antiguos" class="btn btn-antiguos">Antiguos ({antiguos})</a>'
        else:
            html += '<span class="btn" style="background: #ccc; color: #999; cursor: default;">Sin antiguos</span>'
        
        if sin_cambios > 0:
            html += f'<a href="/subsecretaria/{subsec.replace(" ", "%20")}/sin-cambios" class="btn btn-sin">Bien ({sin_cambios})</a>'
        else:
            html += '<span class="btn" style="background: #ccc; color: #999; cursor: default;">Sin bien</span>'
        
        html += """
                    </div>
                </div>
        """
    
    html += """
            </div>
        </div>
    </body>
    </html>
    """
    return html

@app.get("/report/baja", response_class=HTMLResponse)
async def report_baja():
    """Reporte de equipos a dar de baja"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Equipos a Dar de Baja</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f5f5f5;
                padding: 20px;
                color: #333;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 20px;
                border-radius: 5px;
            }
            h1 { color: #d32f2f; text-align: center; }
            h2 { 
                color: #fff;
                background: #d32f2f;
                padding: 10px;
                margin-top: 30px;
                border-radius: 3px;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
                font-size: 0.9em;
            }
            th {
                background: #f5f5f5;
                padding: 10px;
                border: 1px solid #ddd;
                text-align: left;
                font-weight: bold;
            }
            td {
                padding: 8px;
                border: 1px solid #ddd;
            }
            tr:hover {
                background: #f9f9f9;
            }
            .back-btn {
                display: inline-block;
                margin-bottom: 20px;
                padding: 10px 20px;
                background: #2196F3;
                color: white;
                text-decoration: none;
                border-radius: 3px;
            }
            .razon {
                color: #d32f2f;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>🗑️ Equipos a Dar de Baja</h1>
            <p>Total: <strong>""" + str(kpis['total_baja']) + """</strong> equipos</p>
    """
    
    for subsec in sorted(categorias['dar_baja'].keys()):
        equipos = categorias['dar_baja'][subsec]
        html += f"<h2>{subsec} ({len(equipos)} equipos)</h2>"
        html += """
        <table>
            <tr>
                <th>Placa</th>
                <th>Procesador</th>
                <th>SO</th>
                <th>Usabilidad</th>
                <th>Razón de Baja</th>
            </tr>
        """
        for equipo in equipos:
            row = equipo['row']
            html += f"""
            <tr>
                <td>{equipo['placa']}</td>
                <td>{equipo['procesador']}</td>
                <td>{equipo['so']}</td>
                <td>{equipo['usabilidad']}</td>
                <td class="razon">{equipo['razon']}</td>
            </tr>
            """
        html += "</table>"
    
    html += """
        </div>
    </body>
    </html>
    """
    return html

@app.get("/report/repontenciar", response_class=HTMLResponse)
async def report_repontenciar():
    """Reporte de equipos a repontenciar"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Equipos a Repontenciar</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f5f5f5;
                padding: 20px;
                color: #333;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 20px;
                border-radius: 5px;
            }
            h1 { color: #1976d2; text-align: center; }
            h2 { 
                color: #fff;
                background: #1976d2;
                padding: 10px;
                margin-top: 30px;
                border-radius: 3px;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
                font-size: 0.9em;
            }
            th {
                background: #f5f5f5;
                padding: 10px;
                border: 1px solid #ddd;
                text-align: left;
                font-weight: bold;
            }
            td {
                padding: 8px;
                border: 1px solid #ddd;
            }
            tr:hover {
                background: #f9f9f9;
            }
            .back-btn {
                display: inline-block;
                margin-bottom: 20px;
                padding: 10px 20px;
                background: #2196F3;
                color: white;
                text-decoration: none;
                border-radius: 3px;
            }
            .accion {
                color: #1976d2;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>⚡ Equipos a Repontenciar con Windows 11</h1>
            <p>Total: <strong>""" + str(kpis['total_repontenciar']) + """</strong> equipos</p>
    """
    
    for subsec in sorted(categorias['repontenciar_w11'].keys()):
        equipos = categorias['repontenciar_w11'][subsec]
        html += f"<h2>{subsec} ({len(equipos)} equipos)</h2>"
        html += """
        <table>
            <tr>
                <th>Placa</th>
                <th>Procesador</th>
                <th>SO Actual</th>
                <th>Usabilidad</th>
                <th>Acción</th>
            </tr>
        """
        for equipo in equipos:
            row = equipo['row']
            html += f"""
            <tr>
                <td>{equipo['placa']}</td>
                <td>{equipo['procesador']}</td>
                <td>{equipo['so']}</td>
                <td>{equipo['usabilidad']}</td>
                <td class="accion">{equipo['accion']}</td>
            </tr>
            """
        html += "</table>"
    
    html += """
        </div>
    </body>
    </html>
    """
    return html

@app.get("/report/antiguos", response_class=HTMLResponse)
async def report_antiguos():
    """Reporte de equipos antiguos funcionales no potenciables"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Equipos Antiguos No Potenciables</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f5f5f5;
                padding: 20px;
                color: #333;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 20px;
                border-radius: 5px;
            }
            h1 { color: #f57c00; text-align: center; }
            h2 { 
                color: #fff;
                background: #f57c00;
                padding: 10px;
                margin-top: 30px;
                border-radius: 3px;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
                font-size: 0.9em;
            }
            th {
                background: #f5f5f5;
                padding: 10px;
                border: 1px solid #ddd;
                text-align: left;
                font-weight: bold;
            }
            td {
                padding: 8px;
                border: 1px solid #ddd;
            }
            tr:hover {
                background: #f9f9f9;
            }
            .back-btn {
                display: inline-block;
                margin-bottom: 20px;
                padding: 10px 20px;
                background: #2196F3;
                color: white;
                text-decoration: none;
                border-radius: 3px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>⚠️ Equipos Antiguos No Potenciables</h1>
            <p>Total: <strong>""" + str(kpis['total_antiguos_no_potenciables']) + """</strong> equipos</p>
    """
    
    for subsec in sorted(categorias['antiguos_funcionales'].keys()):
        equipos = categorias['antiguos_funcionales'][subsec]
        html += f"<h2>{subsec} ({len(equipos)} equipos)</h2>"
        html += """
        <table>
            <tr>
                <th>Placa</th>
                <th>Procesador</th>
                <th>SO</th>
                <th>Usabilidad</th>
                <th>Observación</th>
            </tr>
        """
        for equipo in equipos:
            row = equipo['row']
            html += f"""
            <tr>
                <td>{equipo['placa']}</td>
                <td>{equipo['procesador']}</td>
                <td>{equipo['so']}</td>
                <td>{equipo['usabilidad']}</td>
                <td>{equipo['razon']}</td>
            </tr>
            """
        html += "</table>"
    
    html += """
        </div>
    </body>
    </html>
    """
    return html

@app.get("/report/sin-cambios", response_class=HTMLResponse)
async def report_sin_cambios():
    """Reporte de equipos sin cambios necesarios"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Equipos Sin Cambios Necesarios</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f5f5f5;
                padding: 20px;
                color: #333;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 20px;
                border-radius: 5px;
            }
            h1 { color: #388e3c; text-align: center; }
            h2 { 
                color: #fff;
                background: #388e3c;
                padding: 10px;
                margin-top: 30px;
                border-radius: 3px;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
                font-size: 0.9em;
            }
            th {
                background: #f5f5f5;
                padding: 10px;
                border: 1px solid #ddd;
                text-align: left;
                font-weight: bold;
            }
            td {
                padding: 8px;
                border: 1px solid #ddd;
            }
            tr:hover {
                background: #f9f9f9;
            }
            .back-btn {
                display: inline-block;
                margin-bottom: 20px;
                padding: 10px 20px;
                background: #2196F3;
                color: white;
                text-decoration: none;
                border-radius: 3px;
            }
            .ok {
                color: #388e3c;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>✅ Equipos Sin Cambios Necesarios</h1>
            <p>Total: <strong>""" + str(kpis['total_sin_cambios']) + """</strong> equipos</p>
    """
    
    for subsec in sorted(categorias['sin_cambios'].keys()):
        equipos = categorias['sin_cambios'][subsec]
        html += f"<h2>{subsec} ({len(equipos)} equipos)</h2>"
        html += """
        <table>
            <tr>
                <th>Placa</th>
                <th>Procesador</th>
                <th>SO</th>
                <th>Usabilidad</th>
                <th>Estado</th>
            </tr>
        """
        for equipo in equipos:
            row = equipo['row']
            html += f"""
            <tr>
                <td>{equipo['placa']}</td>
                <td>{equipo['procesador']}</td>
                <td>{equipo['so']}</td>
                <td>{equipo['usabilidad']}</td>
                <td class="ok">{equipo['estado']}</td>
            </tr>
            """
        html += "</table>"
    
    html += """
        </div>
    </body>
    </html>
    """
    return html

@app.get("/subsecretaria/{nombre}/baja", response_class=HTMLResponse)
async def subsecretaria_baja(nombre: str):
    """Equipos a dar de baja de una subsecretaría específica"""
    if nombre not in categorias['dar_baja']:
        return f"<h1>Subsecretaría no encontrada: {nombre}</h1><a href='/'>Volver</a>"
    
    equipos = categorias['dar_baja'][nombre]
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Baja - {nombre}</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 5px; }}
            h1 {{ color: #d32f2f; }}
            .back-btn {{ display: inline-block; margin-bottom: 20px; padding: 10px 20px; background: #2196F3; color: white; text-decoration: none; border-radius: 3px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 0.9em; }}
            th {{ background: #f5f5f5; padding: 10px; border: 1px solid #ddd; text-align: left; font-weight: bold; }}
            td {{ padding: 8px; border: 1px solid #ddd; }}
            tr:hover {{ background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>🗑️ Equipos a Dar de Baja</h1>
            <h2>{nombre}</h2>
            <p>Total: <strong>{len(equipos)}</strong> equipos</p>
            <table>
                <tr>
                    <th>Placa</th>
                    <th>Procesador</th>
                    <th>SO</th>
                    <th>Usabilidad</th>
                    <th>Razón</th>
                </tr>
    """
    
    for equipo in equipos:
        html += f"""
                <tr>
                    <td>{equipo['placa']}</td>
                    <td>{equipo['procesador']}</td>
                    <td>{equipo['so']}</td>
                    <td>{equipo['usabilidad']}</td>
                    <td style="color: #d32f2f; font-weight: bold;">{equipo['razon']}</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
    </body>
    </html>
    """
    return html

@app.get("/subsecretaria/{nombre}/repontenciar", response_class=HTMLResponse)
async def subsecretaria_repontenciar(nombre: str):
    """Equipos a repontenciar de una subsecretaría específica"""
    if nombre not in categorias['repontenciar_w11']:
        return f"<h1>Subsecretaría no encontrada: {nombre}</h1><a href='/'>Volver</a>"
    
    equipos = categorias['repontenciar_w11'][nombre]
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Repontenciar - {nombre}</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 5px; }}
            h1 {{ color: #4caf50; }}
            .back-btn {{ display: inline-block; margin-bottom: 20px; padding: 10px 20px; background: #2196F3; color: white; text-decoration: none; border-radius: 3px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 0.9em; }}
            th {{ background: #f5f5f5; padding: 10px; border: 1px solid #ddd; text-align: left; font-weight: bold; }}
            td {{ padding: 8px; border: 1px solid #ddd; }}
            tr:hover {{ background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>⚡ Equipos a Repontenciar con Windows 11</h1>
            <h2>{nombre}</h2>
            <p>Total: <strong>{len(equipos)}</strong> equipos</p>
            <table>
                <tr>
                    <th>Placa</th>
                    <th>Procesador</th>
                    <th>SO Actual</th>
                    <th>Usabilidad</th>
                    <th>Acción</th>
                </tr>
    """
    
    for equipo in equipos:
        html += f"""
                <tr>
                    <td>{equipo['placa']}</td>
                    <td>{equipo['procesador']}</td>
                    <td>{equipo['so']}</td>
                    <td>{equipo['usabilidad']}</td>
                    <td style="color: #4caf50; font-weight: bold;">Upgrade Windows 11</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
    </body>
    </html>
    """
    return html

@app.get("/subsecretaria/{nombre}/antiguos", response_class=HTMLResponse)
async def subsecretaria_antiguos(nombre: str):
    """Equipos antiguos de una subsecretaría específica"""
    if nombre not in categorias['antiguos_funcionales']:
        return f"<h1>Subsecretaría no encontrada: {nombre}</h1><a href='/'>Volver</a>"
    
    equipos = categorias['antiguos_funcionales'][nombre]
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Antiguos - {nombre}</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 5px; }}
            h1 {{ color: #ff9800; }}
            .back-btn {{ display: inline-block; margin-bottom: 20px; padding: 10px 20px; background: #2196F3; color: white; text-decoration: none; border-radius: 3px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 0.9em; }}
            th {{ background: #f5f5f5; padding: 10px; border: 1px solid #ddd; text-align: left; font-weight: bold; }}
            td {{ padding: 8px; border: 1px solid #ddd; }}
            tr:hover {{ background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>⚠️ Equipos Antiguos No Potenciables</h1>
            <h2>{nombre}</h2>
            <p>Total: <strong>{len(equipos)}</strong> equipos</p>
            <table>
                <tr>
                    <th>Placa</th>
                    <th>Procesador</th>
                    <th>SO</th>
                    <th>Usabilidad</th>
                    <th>Observación</th>
                </tr>
    """
    
    for equipo in equipos:
        html += f"""
                <tr>
                    <td>{equipo['placa']}</td>
                    <td>{equipo['procesador']}</td>
                    <td>{equipo['so']}</td>
                    <td>{equipo['usabilidad']}</td>
                    <td style="color: #ff9800; font-weight: bold;">{equipo['razon']}</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
    </body>
    </html>
    """
    return html

@app.get("/subsecretaria/{nombre}/sin-cambios", response_class=HTMLResponse)
async def subsecretaria_sin_cambios(nombre: str):
    """Equipos sin cambios de una subsecretaría específica"""
    if nombre not in categorias['sin_cambios']:
        return f"<h1>Subsecretaría no encontrada: {nombre}</h1><a href='/'>Volver</a>"
    
    equipos = categorias['sin_cambios'][nombre]
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Sin Cambios - {nombre}</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 5px; }}
            h1 {{ color: #2e7d32; }}
            .back-btn {{ display: inline-block; margin-bottom: 20px; padding: 10px 20px; background: #2196F3; color: white; text-decoration: none; border-radius: 3px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 0.9em; }}
            th {{ background: #f5f5f5; padding: 10px; border: 1px solid #ddd; text-align: left; font-weight: bold; }}
            td {{ padding: 8px; border: 1px solid #ddd; }}
            tr:hover {{ background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/" class="back-btn">← Volver al Dashboard</a>
            <h1>✓ Equipos Sin Cambios Necesarios</h1>
            <h2>{nombre}</h2>
            <p>Total: <strong>{len(equipos)}</strong> equipos</p>
            <table>
                <tr>
                    <th>Placa</th>
                    <th>Procesador</th>
                    <th>SO</th>
                    <th>Usabilidad</th>
                    <th>Estado</th>
                </tr>
    """
    
    for equipo in equipos:
        html += f"""
                <tr>
                    <td>{equipo['placa']}</td>
                    <td>{equipo['procesador']}</td>
                    <td>{equipo['so']}</td>
                    <td>{equipo['usabilidad']}</td>
                    <td style="color: #2e7d32; font-weight: bold;">✓ Correcto</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
    </body>
    </html>
    """
    return html

@app.get("/api/json")
async def api_json():
    """Descargar análisis completo en JSON"""
    return analysis

@app.get("/subsecretarias/lista", response_class=JSONResponse)
async def lista_subsecretarias():
    """Lista todas las subsecretarías con sus estadísticas"""
    todas_subsecs = set()
    for cat in categorias.values():
        todas_subsecs.update(cat.keys())
    
    resultado = []
    for subsec in sorted(list(todas_subsecs)):
        resultado.append({
            "nombre": subsec,
            "baja": len(categorias['dar_baja'].get(subsec, [])),
            "repontenciar": len(categorias['repontenciar_w11'].get(subsec, [])),
            "antiguos": len(categorias['antiguos_funcionales'].get(subsec, [])),
            "sin_cambios": len(categorias['sin_cambios'].get(subsec, []))
        })
    
    return resultado

if __name__ == '__main__':
    import uvicorn
    print("""
    ✓ FastAPI iniciada
    ✓ Abre en tu navegador: http://localhost:8000
    ✓ Endpoints disponibles:
      - http://localhost:8001/ (Dashboard)
      - http://localhost:8001/subsecretarias (Vista de Subsecretarías)
      - http://localhost:8001/subsecretarias/lista (Estadísticas JSON)
      - http://localhost:8001/report/antiguos (Equipos antiguos)
      - http://localhost:8001/report/sin-cambios (Equipos sin cambios)
      - http://localhost:8001/api/json (Descargar JSON completo)
    """)
    uvicorn.run(app, host="0.0.0.0", port=8001)
