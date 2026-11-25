@echo off
REM Abre a Calculadora de Limites no navegador (cria o ambiente na 1a vez).
cd /d "%~dp0"
if not exist .venv (
    echo Criando ambiente e instalando bibliotecas, aguarde...
    python -m venv .venv || (echo Python nao encontrado. Instale em python.org & pause & exit /b 1)
    .venv\Scripts\pip install -r requirements.txt
)
.venv\Scripts\streamlit run app.py
pause
