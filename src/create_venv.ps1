param()

Write-Host "Creando entorno virtual .venv y instalando dependencias..."
python -m venv .venv
if ($LASTEXITCODE -ne 0) { Write-Error "Error creando venv"; exit 1 }

Write-Host "Actualizando pip e instalando paquetes..."
\.venv\Scripts\python.exe -m pip install --upgrade pip
\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host "Entorno virtual creado en .venv. Para usarlo:
  .\.venv\Scripts\Activate.ps1
Luego ejecutar: .\.venv\Scripts\python.exe split_by_secretaria.py <archivo.xlsx>"
