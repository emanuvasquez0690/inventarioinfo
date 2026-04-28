import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict
from datetime import datetime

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
    """Busca columna por nombre (case-insensitive)"""
    for i, header in enumerate(headers):
        if search_term.lower() in str(header).lower():
            return i
    return -1

def sanitize_sheet_name(name: str) -> str:
    invalid = ['\\', '/', '*', '?', ':', '[', ']']
    s = ''.join('_' if c in invalid else c for c in str(name))
    s = s.strip()
    if len(s) == 0:
        s = 'sin_nombre'
    return s[:31]

def group_by_secretaria(headers, rows, secretaria_idx):
    """Agrupa filas por valor de secretaria"""
    groups = {}
    for row in rows:
        if secretaria_idx >= len(row):
            continue
        secretaria = str(row[secretaria_idx]).strip() or 'SinValor'
        if secretaria not in groups:
            groups[secretaria] = []
        groups[secretaria].append(row)
    return groups

def create_pivot_data(rows, headers, subsecretaria_idx, so_idx, usabilidad_idx):
    """Crea datos pivote por subsecretaria, SO y usabilidad"""
    pivot = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    
    for row in rows:
        subsec = str(row[subsecretaria_idx]).strip() if subsecretaria_idx < len(row) else 'No especificado'
        so = str(row[so_idx]).strip() if so_idx < len(row) else 'No especificado'
        usab = str(row[usabilidad_idx]).strip() if usabilidad_idx < len(row) else 'No especificado'
        
        pivot[subsec][so][usab] += 1
    
    return pivot

def create_output_xlsx(output_path, headers, groups, subsecretaria_idx, so_idx, usabilidad_idx):
    """Crea Excel con hojas de datos + tabla pivote"""
    
    # Crear archivos XML necesarios
    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="xml" ContentType="application/xml"/>
    <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
    <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
    <Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>
    <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
'''
    
    # Agregar worksheets al content types
    for i in range(1, len(groups) + 1):
        content_types_xml += f'    <Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>\n'
    
    content_types_xml += '</Types>'

    rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>'''

    # Recopilar todos los strings
    all_strings = list(headers)
    for secretaria_rows in groups.values():
        for row in secretaria_rows:
            all_strings.extend(str(cell) for cell in row)
    
    all_strings = list(dict.fromkeys(all_strings))  # Eliminar duplicados
    shared_strings_map = {s: i for i, s in enumerate(all_strings)}

    shared_strings_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{}" uniqueCount="{}">
{}
</sst>'''.format(len(all_strings), len(all_strings), 
                 '\n'.join(f'<si><t>{s}</t></si>' for s in all_strings))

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
    <dc:creator>split_by_secretaria_pivot</dc:creator>
    <cp:lastModifiedBy>split_by_secretaria_pivot</cp:lastModifiedBy>
    <dcterms:created xsi:type="dcterms:W3CDTF">{}</dcterms:created>
</cp:coreProperties>'''.format(datetime.now().isoformat())

    # Crear sheets XML
    sheets_xml = ''
    for i, secretaria in enumerate(sorted(groups.keys()), 1):
        safe_name = sanitize_sheet_name(secretaria)
        sheets_xml += f'        <sheet name="{safe_name}" sheetId="{i}" r:id="rId{i+2}"/>\n'

    workbook_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
    <workbookPr date1904="false"/>
    <sheets>
{sheets_xml}    </sheets>
</workbook>'''

    # Crear workbook rels
    workbook_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
'''
    for i in range(1, len(groups) + 1):
        workbook_rels += f'    <Relationship Id="rId{i+2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>\n'
    workbook_rels += '</Relationships>'

    # Crear worksheets
    worksheets = {}
    for sheet_idx, (secretaria, secretaria_rows) in enumerate(sorted(groups.items()), 1):
        # Crear tabla de datos + tabla pivote
        sheet_xml = create_sheet_with_pivot(secretaria_rows, headers, shared_strings_map, 
                                           subsecretaria_idx, so_idx, usabilidad_idx)
        worksheets[sheet_idx] = sheet_xml

    # Crear ZIP
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as xlsx:
        xlsx.writestr('[Content_Types].xml', content_types_xml)
        xlsx.writestr('_rels/.rels', rels_xml)
        xlsx.writestr('xl/_rels/workbook.xml.rels', workbook_rels)
        xlsx.writestr('xl/workbook.xml', workbook_xml)
        xlsx.writestr('xl/styles.xml', styles_xml)
        xlsx.writestr('xl/sharedStrings.xml', shared_strings_xml)
        xlsx.writestr('docProps/core.xml', core_xml)
        
        for sheet_idx, sheet_xml in worksheets.items():
            xlsx.writestr(f'xl/worksheets/sheet{sheet_idx}.xml', sheet_xml)

    print(f'\n✓ Archivo generado: {output_path}')

def create_sheet_with_pivot(data_rows, headers, shared_strings_map, subsec_idx, so_idx, usab_idx):
    """Crea XML de hoja con datos + tabla pivote"""
    
    sheet_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <sheetData>
'''
    
    # Escribir headers
    cells_xml = ''
    for col_idx, header in enumerate(headers, 1):
        str_idx = shared_strings_map.get(str(header), 0)
        cell_ref = get_cell_ref(col_idx, 1)
        cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
    
    sheet_xml += f'        <row r="1">{cells_xml}</row>\n'
    
    # Escribir datos
    for row_num, row in enumerate(data_rows, 2):
        cells_xml = ''
        for col_idx, cell in enumerate(row, 1):
            str_idx = shared_strings_map.get(str(cell), 0)
            cell_ref = get_cell_ref(col_idx, row_num)
            cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
        sheet_xml += f'        <row r="{row_num}">{cells_xml}</row>\n'
    
    # Tabla pivote - comenzar después de los datos
    pivot_start_row = len(data_rows) + 3
    
    # Crear tabla pivote
    pivot_data = create_pivot_data(data_rows, headers, subsec_idx, so_idx, usab_idx)
    
    # Headers de tabla pivote
    pivot_headers = ['Subsecretaría', 'Sistema Operativo', 'Usabilidad', 'Cantidad']
    pivot_rows = []
    
    for subsec in sorted(pivot_data.keys()):
        for so in sorted(pivot_data[subsec].keys()):
            for usab in sorted(pivot_data[subsec][so].keys()):
                count = pivot_data[subsec][so][usab]
                pivot_rows.append([subsec, so, usab, str(count)])
    
    # Escribir tabla pivote
    cells_xml = ''
    for col_idx, header in enumerate(pivot_headers, 1):
        str_idx = shared_strings_map.get(header, 0)
        cell_ref = get_cell_ref(col_idx, pivot_start_row)
        cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
    
    sheet_xml += f'        <row r="{pivot_start_row}">{cells_xml}</row>\n'
    
    # Datos de tabla pivote
    for row_offset, pivot_row in enumerate(pivot_rows, 1):
        row_num = pivot_start_row + row_offset
        cells_xml = ''
        for col_idx, cell in enumerate(pivot_row, 1):
            str_idx = shared_strings_map.get(cell, 0)
            cell_ref = get_cell_ref(col_idx, row_num)
            cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
        sheet_xml += f'        <row r="{row_num}">{cells_xml}</row>\n'
    
    sheet_xml += '''    </sheetData>
</worksheet>'''
    
    return sheet_xml

def get_cell_ref(col, row):
    """Convierte número de columna a referencia Excel"""
    col_letters = ''
    while col > 0:
        col -= 1
        col_letters = chr(65 + col % 26) + col_letters
        col //= 26
    return f'{col_letters}{row}'

def main():
    input_file = '../data/PROCESADORES LISTOS.xlsx'
    output_file = '../output/PROCESADORES_LISTOS_SEPARADO.xlsx'
    
    print(f'Leyendo: {input_file}...')
    rows = read_xlsx(input_file)
    
    if not rows:
        print('✗ El archivo está vacío')
        return False
    
    headers = rows[0]
    data_rows = rows[1:]
    
    # Encontrar columnas importantes
    secretaria_idx = find_column_index(headers, 'secretaria')
    subsecretaria_idx = find_column_index(headers, 'subsecretaria')
    so_idx = find_column_index(headers, 'sistema operativo')
    usabilidad_idx = find_column_index(headers, 'usabilidad')
    
    if secretaria_idx == -1:
        print('✗ No se encontró la columna "secretaria"')
        return False
    
    # Si no encuentra subsecretaria, usar secretaria
    if subsecretaria_idx == -1:
        subsecretaria_idx = secretaria_idx
    
    print(f'\n✓ Columnas encontradas:')
    print(f'  - Secretaría: columna {secretaria_idx + 1}')
    print(f'  - Subsecretaría: columna {subsecretaria_idx + 1}')
    print(f'  - Sistema Operativo: columna {so_idx + 1 if so_idx != -1 else "No encontrada"}')
    print(f'  - Usabilidad: columna {usabilidad_idx + 1 if usabilidad_idx != -1 else "No encontrada"}')
    
    # Agrupar por secretaria
    groups = group_by_secretaria(headers, data_rows, secretaria_idx)
    
    print(f'\n✓ Registros agrupados por secretaría:')
    total_registros = 0
    for secretaria in sorted(groups.keys()):
        count = len(groups[secretaria])
        total_registros += count
        print(f'  - {secretaria}: {count} registros')
    
    # Crear archivo de salida
    create_output_xlsx(output_file, headers, groups, subsecretaria_idx, so_idx, usabilidad_idx)
    print(f'\n✓ Total de registros procesados: {total_registros}')
    print(f'✓ Total de secretarías: {len(groups)}')
    print('✓ ¡Proceso completado!')
    
    return True

if __name__ == '__main__':
    main()
