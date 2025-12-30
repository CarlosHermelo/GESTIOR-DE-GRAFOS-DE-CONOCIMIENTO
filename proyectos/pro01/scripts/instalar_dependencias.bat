@echo off
REM Script de instalación de dependencias para objetivo_generator.py
REM Windows Batch Script

echo ================================================
echo INSTALACION DE DEPENDENCIAS - Objetivo Generator
echo ================================================
echo.

echo Instalando python-dotenv...
pip install python-dotenv

echo.
echo Instalando Google Generative AI...
pip install google-generativeai

echo.
echo ================================================
echo INSTALACION COMPLETADA
echo ================================================
echo.
echo Para ejecutar el script:
echo   python scripts/objetivo_generator.py
echo.
echo Asegurate de configurar scripts/.env con:
echo   PROVEEDOR=google
echo   GOOGLE_API_KEY=tu-api-key-aqui
echo.
pause
