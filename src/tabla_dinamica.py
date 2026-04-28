import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict

def load_shared_strings(xlsx_path):
    try:
        with zipfile.ZipFile(xlsx_path, 'r') as z:
            strings_xml = z.read('xl/sharedStrings.xml')
        root = ET.fromstring(strings_xml)
        strings = []
        for si in root.findall('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
            t_elem = si.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')
            strings.append(t_elem.text if t_elem.text else '')
        return strings
    except:
        return []

def get_cell_value(cell, shared_strings):
    v_elem = cell.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
    if v_elem is None or v_elem.text is None:
        return ''
    
    cell_type = cell.get('t', '')
    value = v_elem.text
    
    if cell_type == 's':
        try:
            return shared_strings[int(value)]
        except (ValueError, IndexError):
            return value
    return value

def read_xlsx(file_path):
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

def find_column_index(headers, search_term):
    """Busca la columna por nombre (case-insensitive)"""
    for i, header in enumerate(headers):
        if search_term.lower() in str(header).lower():
            return i
    return -1

def create_pivot_table(input_file, output_file):
    """Crea tabla dinámica con obsolecencia y SO por secretaria"""
    
    print(f'Leyendo: {input_file}...')
    rows = read_xlsx(input_file)
    
    if not rows:
        print('✗ El archivo está vacío')
        return False
    
    headers = rows[0]
    data_rows = rows[1:]
    
    # Encontrar columnas importantes
    secretaria_idx = find_column_index(headers, 'secretaria')
    obsolecencia_idx = find_column_index(headers, 'obsolescencia')
    so_idx = find_column_index(headers, 'sistema operativo')
    
    # Si no encuentra, intentar con abreviaturas
    if obsolecencia_idx == -1:
        obsolecencia_idx = find_column_index(headers, 'obsolet')
    if so_idx == -1:
        so_idx = find_column_index(headers, 'sistema')
    if so_idx == -1:
        so_idx = find_column_index(headers, 'operativo')
    
    print(f"\n✓ Columnas encontradas:")
    print(f"  - secretaria: índice {secretaria_idx + 1}")
    print(f"  - obsolescencia: índice {obsolecencia_idx + 1 if obsolecencia_idx != -1 else 'No encontrada'}")
    print(f"  - sistema operativo: índice {so_idx + 1 if so_idx != -1 else 'No encontrada'}")
    
    if secretaria_idx == -1:
        print('\n✗ No se encontró la columna "secretaria"')
        return False
    
    # Crear tabla pivote: secretaria -> SO -> obsolescencia -> conteo
    pivot = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    
    for row in data_rows:
        if secretaria_idx >= len(row):
            continue
        
        secretaria = str(row[secretaria_idx]).strip() or 'SinValor'
        obsolescencia = str(row[obsolecencia_idx]).strip() if obsolecencia_idx < len(row) else 'No especificado'
        so = str(row[so_idx]).strip() if so_idx < len(row) else 'No especificado'
        
        pivot[secretaria][so][obsolescencia] += 1
    
    # Crear archivo Excel con tabla pivote
    create_pivot_xlsx(output_file, pivot)
    
    return True

def create_pivot_xlsx(output_path, pivot_data):
    """Crea el Excel con la tabla pivote"""
    
    # Calcular datos para las filas
    rows_data = []
    
    for secretaria in sorted(pivot_data.keys()):
        for so in sorted(pivot_data[secretaria].keys()):
            for obsolescencia in sorted(pivot_data[secretaria][so].keys()):
                count = pivot_data[secretaria][so][obsolescencia]
                rows_data.append([secretaria, so, obsolescencia, count])
    
    # Headers
    headers = ['Secretaría', 'Sistema Operativo', 'Obsolescencia', 'Cantidad']
    
    # Crear XML
    shared_strings = [h for h in headers]
    shared_strings += [str(cell) for row in rows_data for cell in row]
    shared_strings = list(dict.fromkeys(shared_strings))  # Eliminar duplicados
    shared_strings_map = {s: i for i, s in enumerate(shared_strings)}
    
    # Contenido XML
    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="xml" ContentType="application/xml"/>
    <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
    <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
    <Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>
    <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
    <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
</Types>'''

    rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>'''

    shared_strings_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{}" uniqueCount="{}">
{}
</sst>'''.format(len(shared_strings), len(shared_strings), 
                 '\n'.join(f'<si><t>{s}</t></si>' for s in shared_strings))

    workbook_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
    <workbookPr date1904="false"/>
    <sheets>
        <sheet name="TablaPI" sheetId="1" r:id="rId3"/>
    </sheets>
</workbook>'''

    workbook_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
    <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>'''

    styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <fonts><font><sz val="11"/><color theme="1"/><name val="Calibri"/><family val="2"/></font></fonts>
    <fills><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>
    <borders><border><left/><right/><top/><bottom/><diagonal/></border></borders>
    <cellStyleXfs><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
    <cellXfs><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>
</styleSheet>'''

    core_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <dc:creator>tabla_dinamica</dc:creator>
    <cp:lastModifiedBy>tabla_dinamica</cp:lastModifiedBy>
</cp:coreProperties>'''

    # Crear sheet XML con datos
    sheet_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <sheetData>
'''
    
    # Headers
    cells_xml = ''
    for col_idx, header in enumerate(headers, 1):
        str_idx = shared_strings_map[header]
        cell_ref = ''.join([chr(65 + (col_idx - 1) // 26) if (col_idx - 1) // 26 > 0 else '', 
                           chr(65 + (col_idx - 1) % 26)]) + '1'
        cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
    
    sheet_xml += f'        <row r="1">{cells_xml}</row>\n'
    
    # Data
    for row_num, row in enumerate(rows_data, 2):
        cells_xml = ''
        for col_idx, cell in enumerate(row, 1):
            str_idx = shared_strings_map[str(cell)]
            cell_ref = ''.join([chr(65 + (col_idx - 1) // 26) if (col_idx - 1) // 26 > 0 else '', 
                               chr(65 + (col_idx - 1) % 26)]) + str(row_num)
            cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
        sheet_xml += f'        <row r="{row_num}">{cells_xml}</row>\n'
    
    sheet_xml += '''    </sheetData>
</worksheet>'''

    # Crear ZIP
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as xlsx:
        xlsx.writestr('[Content_Types].xml', content_types_xml)
        xlsx.writestr('_rels/.rels', rels_xml)
        xlsx.writestr('xl/_rels/workbook.xml.rels', workbook_rels)
        xlsx.writestr('xl/workbook.xml', workbook_xml)
        xlsx.writestr('xl/styles.xml', styles_xml)
        xlsx.writestr('xl/sharedStrings.xml', shared_strings_xml)
        xlsx.writestr('docProps/core.xml', core_xml)
        xlsx.writestr('xl/worksheets/sheet1.xml', sheet_xml)
    
    print(f'\n✓ Tabla pivote generada: {output_path}')
    print(f'✓ Total de filas: {len(rows_data)}')

if __name__ == '__main__':
    input_file = 'PROCESADORES LISTOS.xlsx'
    output_file = 'tabla_dinamica_obsolescencia_so.xlsx'
    
    if create_pivot_table(input_file, output_file):
        print('\n✓ ¡Proceso completado!')
    else:
        print('\n✗ Proceso fallido')
        sys.exit(1)
