#!/bin/bash

# Wrapper script per avviare il Financial Assistant
# Utilizzo: ./start_assistant.sh

cd "$(dirname "$0")"

# Attiva virtual environment
source venv/bin/activate

# Verifica API key
if grep -q "your_gemini_api_key_here" .env 2>/dev/null; then
    echo "⚠️  ATTENZIONE: Configura prima la GOOGLE_API_KEY in .env"
    echo ""
    echo "Apri il file .env e sostituisci 'your_gemini_api_key_here'"
    echo "con la tua chiave API di Google Gemini."
    echo ""
    echo "Ottieni una chiave su: https://makersuite.google.com/app/apikey"
    exit 1
fi

echo "🤖 Avvio Financial Assistant..."
echo ""

# Avvia l'assistente in modalità testo
python -m src.main --mode text
