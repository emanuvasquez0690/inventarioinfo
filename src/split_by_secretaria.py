import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

def sanitize_sheet_name(name: str) -> str:
    invalid = ['\\', '/', '*', '?', ':', '[', ']']
    s = ''.join('_' if c in invalid else c for c in str(name))
    s = s.strip()
    if len(s) == 0:
        s = 'sin_nombre'
    return s[:31]

def load_shared_strings(xlsx):
    """Carga los shared strings del archivo Excel"""
    try:
        strings_xml = xlsx.read('xl/sharedStrings.xml')
        root = ET.fromstring(strings_xml)
        strings = []
        for si in root.findall('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
            t_elem = si.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')
            if t_elem is not None:
                strings.append(t_elem.text or '')
            else:
                strings.append('')
        return strings
    except:
        return []

def get_cell_value(cell, shared_strings):
    """Extrae el valor de una celda, usando shared strings si es necesario"""
    v_elem = cell.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
    if v_elem is None or v_elem.text is None:
        return ''
    
    cell_type = cell.get('t', '')
    value = v_elem.text
    
    if cell_type == 's':  # String stored in shared strings
        try:
            return shared_strings[int(value)]
        except (ValueError, IndexError):
            return value
    return value

def read_xlsx(file_path):
    """Lee un archivo Excel y devuelve (headers, rows)"""
    with zipfile.ZipFile(file_path, 'r') as xlsx:
        shared_strings = load_shared_strings(xlsx)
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

def get_secretaria_column_index(headers):
    """Encuentra el índice de la columna 'secretaria'"""
    for i, header in enumerate(headers):
        if str(header).lower().strip() == 'secretaria':
            return i
    return -1

def group_by_secretaria(headers, rows, secretaria_idx):
    """Agrupa filas por valor de secretaria"""
    groups = {}
    for row in rows:
        if secretaria_idx < len(row):
            secretaria = str(row[secretaria_idx]).strip() or 'SinValor'
        else:
            secretaria = 'SinValor'
        
        if secretaria not in groups:
            groups[secretaria] = []
        groups[secretaria].append(row)
    
    return groups

def create_xlsx_from_scratch(output_path, headers, groups):
    """Crea un archivo Excel desde cero usando estructura XML"""
    # Create [Content_Types].xml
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

    # Create shared strings
    shared_strings = set()
    for headers_row in [headers]:
        for cell in headers_row:
            shared_strings.add(str(cell))
    for secretaria_rows in groups.values():
        for row in secretaria_rows:
            for cell in row:
                shared_strings.add(str(cell))
    
    shared_strings = list(shared_strings)
    shared_strings_map = {s: i for i, s in enumerate(shared_strings)}
    
    shared_strings_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{}" uniqueCount="{}">
{}
</sst>'''.format(len(shared_strings), len(shared_strings), 
                 '\n'.join(f'<si><t>{s}</t></si>' for s in shared_strings))
    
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
    <dc:creator>split_by_secretaria</dc:creator>
    <cp:lastModifiedBy>split_by_secretaria</cp:lastModifiedBy>
    <dcterms:created xsi:type="dcterms:W3CDTF">{}</dcterms:created>
</cp:coreProperties>'''.format(datetime.now().isoformat())
    
    # Create workbook with all sheets
    sheet_count = len(groups)
    sheets_xml = ''.join(f'<sheet name="{sanitize_sheet_name(name)}" sheetId="{i+1}" r:id="rId{i+3}"/>' 
                        for i, name in enumerate(sorted(groups.keys())))
    
    workbook_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
    <workbookPr date1904="false"/>
    <workbookProtection/>
    <sheets>
{sheets_xml}
    </sheets>
</workbook>'''
    
    # Create worksheets
    worksheets = {}
    for idx, (secretaria, rows) in enumerate(sorted(groups.items()), 1):
        sheet_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <sheetData>
'''
        # Add headers
        cells_xml = ''
        for col_idx, header in enumerate(headers, 1):
            str_idx = shared_strings_map[str(header)]
            cell_ref = f'{chr(64 + col_idx if col_idx <= 26 else 64 + col_idx // 26)}{1 if col_idx <= 26 else chr(65 + col_idx % 26) + "1"}'
            cell_ref = ''.join([chr(65 + (col_idx - 1) // 26) if (col_idx - 1) // 26 > 0 else '', 
                               chr(65 + (col_idx - 1) % 26)]) + '1'
            cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
        
        sheet_xml += f'        <row r="1">{cells_xml}</row>\n'
        
        # Add data rows
        for row_num, row in enumerate(rows, 2):
            cells_xml = ''
            for col_idx, cell in enumerate(row, 1):
                str_idx = shared_strings_map[str(cell)]
                cell_ref = ''.join([chr(65 + (col_idx - 1) // 26) if (col_idx - 1) // 26 > 0 else '', 
                                   chr(65 + (col_idx - 1) % 26)]) + str(row_num)
                cells_xml += f'<c r="{cell_ref}" t="s"><v>{str_idx}</v></c>'
            sheet_xml += f'        <row r="{row_num}">{cells_xml}</row>\n'
        
        sheet_xml += '''    </sheetData>
</worksheet>'''
        worksheets[idx] = sheet_xml
    
    # Create workbook rels
    workbook_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
'''
    for i in range(1, sheet_count + 1):
        workbook_rels += f'    <Relationship Id="rId{i+2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>\n'
    workbook_rels += '</Relationships>'
    
    # Create ZIP file
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as xlsx:
        xlsx.writestr('[Content_Types].xml', content_types_xml)
        xlsx.writestr('_rels/.rels', rels_xml)
        xlsx.writestr('xl/_rels/workbook.xml.rels', workbook_rels)
        xlsx.writestr('xl/workbook.xml', workbook_xml)
        xlsx.writestr('xl/styles.xml', styles_xml)
        xlsx.writestr('xl/sharedStrings.xml', shared_strings_xml)
        xlsx.writestr('docProps/core.xml', core_xml)
        
        for sheet_id, sheet_xml in worksheets.items():
            xlsx.writestr(f'xl/worksheets/sheet{sheet_id}.xml', sheet_xml)
    
    print(f'✓ Generado: {output_path} (Excel con {sheet_count} hojas)')

def main():
    if len(sys.argv) < 2:
        print('Uso: python split_by_secretaria.py <archivo.xlsx>')
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f'✗ Archivo no encontrado: {input_path}')
        sys.exit(1)

    print(f'Leyendo: {input_path}...')
    rows = read_xlsx(input_path)
    
    if not rows:
        print('✗ El archivo está vacío')
        sys.exit(1)
    
    headers = rows[0]
    data_rows = rows[1:]
    
    secretaria_idx = get_secretaria_column_index(headers)
    if secretaria_idx == -1:
        print('✗ No se encontró la columna "secretaria"')
        print(f'  Columnas disponibles: {", ".join(str(h) for h in headers[:10])}...' if len(headers) > 10 else f'  Columnas: {", ".join(str(h) for h in headers)}')
        sys.exit(1)
    
    print(f'✓ Encontrada columna "secretaria" en posición {secretaria_idx + 1}')
    groups = group_by_secretaria(headers, data_rows, secretaria_idx)
    
    print(f'✓ Agrupados {len(data_rows)} registros en {len(groups)} secretarias:')
    for secretaria, rows_list in sorted(groups.items()):
        print(f'  - {secretaria}: {len(rows_list)} registros')
    
    output_path = input_path.parent / 'output_by_secretaria.xlsx'
    try:
        create_xlsx_from_scratch(output_path, headers, groups)
        print('✓ ¡Proceso completado!')
    except Exception as e:
        print(f'✗ Error: {e}')
        sys.exit(1)

if __name__ == '__main__':
    main()
