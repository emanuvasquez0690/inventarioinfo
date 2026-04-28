Proyecto para separar registros por la columna secretaria y generar un Excel organizado.

Instrucciones rápidas:

- Coloca tu archivo Excel de entrada en la raíz del proyecto. Por defecto el script busca `PROCESADORES LISTOS.xlsx`.
- Crear entorno virtual y dependencias:

  PowerShell:

  ```powershell
  .\create_venv.ps1
  ```

- Ejecutar el script (ejemplo):

  ```powershell
  .\.venv\Scripts\python.exe split_by_secretaria.py "PROCESADORES LISTOS.xlsx"
  ```

Salida:
- `output_by_secretaria.xlsx` en la raíz del proyecto con una hoja por cada secretaria.
