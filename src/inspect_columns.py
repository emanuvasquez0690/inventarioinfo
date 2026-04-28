import zipfile
import xml.etree.ElementTree as ET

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

rows = read_all_rows('PROCESADORES LISTOS.xlsx')
headers = rows[0]

print("COLUMNAS IDENTIFICADAS:")
print("="*60)
for i, h in enumerate(headers, 1):
    print(f"{i:2d}. {h}")

print("\n\nCOLUMNAS CLAVE:")
print("="*60)
for i, h in enumerate(headers, 1):
    h_lower = h.lower()
    if 'procesador' in h_lower:
        print(f"Procesador: columna {i}")
    elif 'subsecretaria' in h_lower:
        print(f"Subsecretaría: columna {i}")
    elif 'usabilidad' in h_lower:
        print(f"Usabilidad: columna {i}")
    elif 'sistema' in h_lower and 'operativo' in h_lower:
        print(f"Sistema Operativo: columna {i}")
