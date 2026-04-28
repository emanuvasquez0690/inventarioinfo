"""
Script de análisis de equipos por subsecretaría
Aplica condiciones:
- Windows < 10: baja
- Usabilidad = Obsoleto/No Funcional: baja
- Intel i5-7500T o i5-6500T + Funcional: repontenciar con W11
- Procesadores antiguos + Funcional: mostrar aparte
- Windows 11 + Funcional: no hacer nada
"""

import zipfile
import xml.etree.ElementTree as ET
import json
from collections import defaultdict

def load_shared_strings(xlsx_path):
    with zipfile.ZipFile(xlsx_path, 'r') as z:
        strings_xml = z.read('xl/sharedStrings.xml')
    root = ET.fromstring(strings_xml)
    strings = []
    for si in root.findall('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
        t_elem = si.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')
        strings.append(t_elem.text if t_elem.text else '')
    return strings

def get_cell_value(cell, shared_strings):
    v_elem = cell.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
    if v_elem is None or v_elem.text is None:
        return ''
    cell_type = cell.get('t', '')
    value = v_elem.text
    if cell_type == 's':
        try:
            return shared_strings[int(value)]
        except:
            return value
    return value

def read_all_rows(file_path):
    with zipfile.ZipFile(file_path, 'r') as xlsx:
        shared_strings = load_shared_strings(file_path)
        xml_data = xlsx.read('xl/worksheets/sheet1.xml')
    
    root = ET.fromstring(xml_data)
    ns_main = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    
    rows = []
    for row in root.findall(f'.//{ns_main}row'):
        cells = []
        for cell in row.findall(f'{ns_main}c'):
            value = get_cell_value(cell, shared_strings)
            cells.append(value)
        if cells:
            rows.append(cells)
    return rows

class EquipmentAnalyzer:
    def __init__(self, rows):
        self.headers = rows[0]
        self.data = rows[1:]
        
        # Identificar índices de columnas clave (basado en revisión del archivo)
        self.procesador_idx = 9      # columna 10: Procesador (0-indexed)
        self.so_idx = 15             # columna 16: Sistema Operativo
        self.usabilidad_idx = 26     # columna 27: Usabilidad
        self.subsecretaria_idx = 21  # columna 22: SubSecretaría
        self.placa_idx = 0           # columna 1: Placa
        
        # Categorías
        self.dar_baja = defaultdict(list)           # Subsec -> equipos
        self.repontenciar_w11 = defaultdict(list)   # Subsec -> equipos
        self.antiguos_funcionales = defaultdict(list)  # Subsec -> equipos
        self.sin_cambios = defaultdict(list)        # Subsec -> equipos
        
        # Procesadores objetivo para repontenciación
        self.target_processors = [
            'intel core i5-7500t',
            'intel core i5-6500t',
            'i5-7500t',
            'i5-6500t'
        ]
        
        # Procesadores antiguos (no potenciables pero en funcional)
        self.ancient_processors = [
            'intel core i3',
            'intel core i5-2',
            'intel core i5-3',
            'intel core i5-4',
            'intel pentium',
            'amd athlon',
            'amd e-series'
        ]
    
    def _find_column(self, search_term):
        for i, h in enumerate(self.headers):
            if search_term.lower() in str(h).lower():
                return i
        return -1
    
    def _extract_windows_version(self, so_str):
        """Extrae versión de Windows del string"""
        so_lower = str(so_str).lower()
        if 'windows 11' in so_lower:
            return 11
        elif 'windows 10' in so_lower:
            return 10
        elif 'windows 7' in so_lower:
            return 7
        elif 'windows 8' in so_lower:
            return 8
        elif 'linux' in so_lower or 'ubuntu' in so_lower:
            return 0
        return None
    
    def _is_target_processor(self, proc_str):
        """Verifica si es i5-7500T o i5-6500T"""
        proc_lower = str(proc_str).lower()
        return any(target in proc_lower for target in self.target_processors)
    
    def _is_ancient_processor(self, proc_str):
        """Verifica si es procesador muy antiguo"""
        proc_lower = str(proc_str).lower()
        return any(ancient in proc_lower for ancient in self.ancient_processors)
    
    def get_subsecretaria(self, row):
        if self.subsecretaria_idx >= 0 and self.subsecretaria_idx < len(row):
            return str(row[self.subsecretaria_idx]).strip() or 'No especificada'
        return 'No especificada'
    
    def get_full_row_dict(self, row):
        """Retorna diccionario con todos los datos de la fila"""
        return {
            f'col_{i+1}': val for i, val in enumerate(row)
        }
    
    def analyze(self):
        for row in self.data:
            if len(row) < max(self.so_idx, self.usabilidad_idx, self.procesador_idx) + 1:
                continue
            
            subsec = self.get_subsecretaria(row)
            so = str(row[self.so_idx]).strip()
            usabilidad = str(row[self.usabilidad_idx]).strip()
            procesador = str(row[self.procesador_idx]).strip()
            placa = str(row[self.placa_idx]).strip()
            
            windows_ver = self._extract_windows_version(so)
            
            # CONDICIÓN 1: Windows < 10 → BAJA
            if windows_ver is not None and windows_ver < 10:
                self.dar_baja[subsec].append({
                    'row': row,
                    'placa': placa,
                    'procesador': procesador,
                    'so': so,
                    'usabilidad': usabilidad,
                    'razon': f'Windows {windows_ver} (< 10)'
                })
            # CONDICIÓN 2: Obsoleto o No Funcional → BAJA
            elif 'obsoleto' in usabilidad.lower() or 'no funcional' in usabilidad.lower():
                self.dar_baja[subsec].append({
                    'row': row,
                    'placa': placa,
                    'procesador': procesador,
                    'so': so,
                    'usabilidad': usabilidad,
                    'razon': f'Usabilidad: {usabilidad}'
                })
            # CONDICIÓN 3: i5-7500T o i5-6500T + Funcional → REPONTENCIAR
            elif 'funcional' in usabilidad.lower() and self._is_target_processor(procesador):
                self.repontenciar_w11[subsec].append({
                    'row': row,
                    'placa': placa,
                    'procesador': procesador,
                    'so': so,
                    'usabilidad': usabilidad,
                    'accion': 'Repontenciar con Windows 11'
                })
            # CONDICIÓN 4: Procesador antiguo + Funcional → APARTE
            elif 'funcional' in usabilidad.lower() and self._is_ancient_processor(procesador):
                self.antiguos_funcionales[subsec].append({
                    'row': row,
                    'placa': placa,
                    'procesador': procesador,
                    'so': so,
                    'usabilidad': usabilidad,
                    'razon': 'Procesador muy antiguo, no potenciable'
                })
            # CONDICIÓN 5: Windows 11 + Funcional → SIN CAMBIOS
            elif windows_ver == 11 and 'funcional' in usabilidad.lower():
                self.sin_cambios[subsec].append({
                    'row': row,
                    'placa': placa,
                    'procesador': procesador,
                    'so': so,
                    'usabilidad': usabilidad,
                    'estado': 'Óptimo - No requiere cambios'
                })
    
    def get_kpis(self):
        total_repontenciar = sum(len(equips) for equips in self.repontenciar_w11.values())
        total_baja = sum(len(equips) for equips in self.dar_baja.values())
        total_w11_posible = total_repontenciar  # Los repontenciables pueden recibir W11
        total_sin_cambios = sum(len(equips) for equips in self.sin_cambios.values())
        
        return {
            'total_equipos': len(self.data),
            'total_repontenciar': total_repontenciar,
            'total_baja': total_baja,
            'total_windows11_posible': total_w11_posible,
            'total_sin_cambios': total_sin_cambios,
            'total_antiguos_no_potenciables': sum(len(equips) for equips in self.antiguos_funcionales.values())
        }
    
    def get_data_by_subsecretaria(self):
        return {
            'dar_baja': dict(self.dar_baja),
            'repontenciar_w11': dict(self.repontenciar_w11),
            'antiguos_funcionales': dict(self.antiguos_funcionales),
            'sin_cambios': dict(self.sin_cambios)
        }


# Main
if __name__ == '__main__':
    import os
    from pathlib import Path
    
    # Obtener ruta del directorio padre (raíz del proyecto)
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    input_file = project_root / 'data' / 'PROCESADORES LISTOS.xlsx'
    output_file = project_root / 'output' / 'analisis.json'
    
    print("Leyendo archivo...")
    rows = read_all_rows(str(input_file))
    print(f"Total de registros: {len(rows) - 1}")
    
    print("\nAnalizando equipos...")
    analyzer = EquipmentAnalyzer(rows)
    analyzer.analyze()
    
    kpis = analyzer.get_kpis()
    print("\n" + "="*60)
    print("KPIs PRINCIPALES")
    print("="*60)
    print(f"Total de equipos: {kpis['total_equipos']}")
    print(f"Total a repontenciar: {kpis['total_repontenciar']}")
    print(f"Total de baja: {kpis['total_baja']}")
    print(f"Total con Windows 11 posible: {kpis['total_windows11_posible']}")
    print(f"Total sin cambios necesarios: {kpis['total_sin_cambios']}")
    print(f"Total antiguos no potenciables: {kpis['total_antiguos_no_potenciables']}")
    
    # Guardar análisis en JSON
    analysis_data = {
        'kpis': kpis,
        'headers': rows[0],
        'categorias': analyzer.get_data_by_subsecretaria()
    }
    
    with open(str(output_file), 'w', encoding='utf-8') as f:
        json.dump(analysis_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n✓ Análisis guardado en output/analisis.json")
    print(f"✓ Subsecretarías con repontenciación: {len(analyzer.repontenciar_w11)}")
    print(f"✓ Subsecretarías con baja: {len(analyzer.dar_baja)}")
