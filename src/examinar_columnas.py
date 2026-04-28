import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

def load_shared_strings(xlsx_path):
    """Carga strings compartidos"""
    with zipfile.ZipFile(xlsx_path, 'r') as z:
        try:
            strings_xml = z.read('xl/sharedStrings.xml')
            root = ET.fromstring(strings_xml)
            strings = []
            for si in root.findall('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
                t = si.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')
                strings.append(t.text if t is not None else '')
            return strings
        except:
            return []

def get_headers(xlsx_path):
    """Extrae headers de la primera fila con contenido"""
    shared_strings = load_shared_strings(xlsx_path)
    
    with zipfile.ZipFile(xlsx_path, 'r') as z:
        sheet_xml = z.read('xl/worksheets/sheet1.xml')
    
    root = ET.fromstring(sheet_xml)
    rows = root.findall('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row')
    
    # Buscar la primera fila con contenido
    for first_row in rows:
        cells = first_row.findall('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c')
        if not cells:
            continue
            
        headers = []
        for cell in cells:
            v = cell.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
            t = cell.get('t', '')
            
            if v is not None and v.text:
                if t == 's':  # string index
                    try:
                        idx = int(v.text)
                        headers.append(shared_strings[idx] if idx < len(shared_strings) else str(idx))
                    except:
                        headers.append(v.text)
                else:
                    headers.append(v.text)
        
        if headers:
            return headers
    
    return []

if __name__ == '__main__':
    xlsx = 'PROCESADORES LISTOS.xlsx'
    headers = get_headers(xlsx)
    
    print(f"Total de columnas: {len(headers)}\n")
    for i, header in enumerate(headers, 1):
        print(f"{i:2d}. {header}")
