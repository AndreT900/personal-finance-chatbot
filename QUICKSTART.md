# 🚀 Financial Assistant - Pronto all'Uso!

## Tutto è già configurato! 

✅ Dipendenze installate  
✅ Database inizializzato con 150 transazioni fittizie  
✅ Gemini 2.5 Flash configurato  
✅ 8 categorie di spesa italiane  
✅ Budget mensili predefiniti  

---

## 🎯 Come Avviare l'Assistente

### Metodo Rapido

```bash
./start_assistant.sh
```

### Metodo Manuale

```bash
source venv/bin/activate
python -m src.main --mode text
```

---

## 📝 Prima di Iniziare

**IMPORTANTE**: Inserisci la tua API key di Google Gemini nel file `.env`:

```bash
# Apri .env e modifica questa riga:
GOOGLE_API_KEY=la_tua_chiave_api_qui
```

**Come ottenere la chiave**:
1. Vai su https://makersuite.google.com/app/apikey
2. Clicca "Create API Key"
3. Copia la chiave
4. Incollala nel file `.env`

---

## 💬 Query di Esempio

Prova queste domande all'assistente:

```
"Quanto ho speso questa settimana?"
"Spese in supermercati questo mese"
"Qual è il mio bilancio?"
"Budget rimanente per ristoranti"
"Quanto ho speso oggi?"
"Totale spese ultimi 7 giorni"
"Spese in trasporti"
```

---

## 📊 Dati Fittizi Disponibili

Il database contiene già:

- **150 transazioni** distribuite su 90 giorni
- **8 categorie**: Supermercati, Ristoranti, Trasporti, Bollette, Intrattenimento, Salute, Abbigliamento, Altro
- **Merchant realistici italiani** (Esselunga, Conad, Trenitalia, etc.)
- **Budget mensili** preconfigurati per ogni categoria

---

## ⚙️ Configurazione Attuale

```yaml
LLM Provider: Gemini
Model: gemini-2.5-flash
ASR Provider: local (faster-whisper)
Database: SQLite (data/financial.db)
```

---

## 🎮 Modalità Disponibili

### Modalità Testo (Consigliata)
```bash
python -m src.main --mode text
```

### Modalità Voice (Richiede microfono)
```bash
python -m src.main --mode voice
```
Premi INVIO per registrare 5 secondi, oppure scrivi testo.

---

## 🛠️ Comandi Utili

```bash
# Verifica installazione
python quick_test.py

# Esegui test suite
source venv/bin/activate
pytest tests/ -v

# Esegui demo
python demo.py

# Rigenera database
python -c "from src.data.sample_data import populate_database; populate_database('sqlite:///data/financial.db', 150)"
```

---

## 📖 Per Maggiori Informazioni

- **README.md**: Documentazione completa
- **TESTING.md**: Guida ai test
- **walkthrough.md**: Walkthrough tecnico

---

## 🚨 Risoluzione Problemi

### Errore: "GOOGLE_API_KEY not found"
→ Configura la chiave API in `.env`

### Errore: "No module named..."
→ Reinstalla dipendenze: `pip install langchain langchain-google-genai langgraph sqlalchemy google-generativeai`

### Database vuoto
→ Popola di nuovo: `python -c "from src.data.sample_data import populate_database; populate_database('sqlite:///data/financial.db', 150)"`

---

## 🎉 Sei Pronto!

Tutto è configurato. Basta avviare:

```bash
./start_assistant.sh
```

E inizia a chattare con il tuo assistente finanziario! 🤖💰
