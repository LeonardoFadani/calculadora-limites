#!/usr/bin/env bash
# Abre a Calculadora de Limites no navegador (cria o ambiente na 1ª vez).
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
fi
.venv/bin/streamlit run app.py
