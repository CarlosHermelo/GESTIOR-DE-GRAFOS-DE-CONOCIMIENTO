@echo off
REM Script de instalación para ontologia_builder.py
REM Autor: Sistema Claude Code - Agente ontologia_txt
REM Fecha: 2025-12-26

echo ============================================================
echo Instalando dependencias para ontologia_builder.py
echo ============================================================
echo.

echo Instalando google-generativeai y python-dotenv...
pip install -r requirements_ontologia.txt

echo.
echo ============================================================
echo Instalacion completada!
echo ============================================================
echo.
echo Para ejecutar el script:
echo   python ontologia_builder.py
echo.
pause
