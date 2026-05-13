@echo off
echo Creando entorno virtual...
python -m venv venv

echo Instalando dependencias...
call venv\Scripts\pip install -r requirements.txt

echo.
echo Listo! Para ejecutar el scraper:
echo   1. venv\Scripts\activate
echo   2. python run.py
