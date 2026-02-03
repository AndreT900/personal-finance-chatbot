#!/bin/bash

# Script per testare il Financial Agent
# Utilizzo: ./test_project.sh

set -e  # Exit on error

echo "=============================================="
echo "  Financial Agent - Test Setup Script"
echo "=============================================="
echo ""

# Check Python version
echo "1. Verificando versione Python..."
python3 --version
echo "✓ Python installato"
echo ""

# Create virtual environment
echo "2. Creando virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment creato"
else
    echo "✓ Virtual environment già esistente"
fi
echo ""

# Activate virtual environment
echo "3. Attivando virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment attivato"
echo ""

# Upgrade pip
echo "4. Aggiornando pip..."
pip install --upgrade pip -q
echo "✓ pip aggiornato"
echo ""

# Install dependencies
echo "5. Installando dipendenze..."
pip install -r requirements.txt -q
echo "✓ Dipendenze installate"
echo ""

# Check for API key
echo "6. Verificando configurazione..."
if grep -q "your_gemini_api_key_here" .env; then
    echo "⚠️  ATTENZIONE: Inserisci la tua GOOGLE_API_KEY nel file .env"
    echo "   Apri .env e sostituisci 'your_gemini_api_key_here' con la tua chiave"
else
    echo "✓ API key configurata"
fi
echo ""

# Run demo script
echo "7. Eseguendo demo script..."
python demo.py
echo ""

# Run tests
echo "8. Eseguendo test suite..."
pytest tests/ -v
echo ""

echo "=============================================="
echo "  ✓ Setup completato con successo!"
echo "=============================================="
echo ""
echo "Per avviare l'assistente:"
echo "  source venv/bin/activate"
echo "  python -m src.main --mode text"
echo ""
