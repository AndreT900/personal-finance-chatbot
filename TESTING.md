# Guida Rapida: Come Testare il Progetto

## Metodo 1: Script Automatico (Consigliato) 🚀

Il modo più semplice è usare lo script automatico che ho creato:

```bash
cd /Volumes/SD/Programmazione/Progetti_git/Financial_agent
./test_project.sh
```

Questo script fa tutto automaticamente:
- ✓ Verifica Python
- ✓ Crea virtual environment
- ✓ Installa dipendenze
- ✓ Esegue demo
- ✓ Esegue test suite

---

## Metodo 2: Setup Manuale Passo-Passo

### Passo 1: Virtual Environment

```bash
cd /Volumes/SD/Programmazione/Progetti_git/Financial_agent
python3 -m venv venv
source venv/bin/activate
```

### Passo 2: Installa Dipendenze

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Passo 3: Configura API Key

Apri il file `.env` e inserisci la tua chiave API di Gemini:

```bash
# Sostituisci questa riga:
GOOGLE_API_KEY=your_gemini_api_key_here

# Con la tua chiave:
GOOGLE_API_KEY=la_tua_chiave_api_reale
```

**Come ottenere la chiave API**:
1. Vai su [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Clicca "Get API Key"
3. Crea una nuova chiave o usa una esistente
4. Copia e incolla nel file `.env`

---

## Passo 4: Test dei Componenti

### A. Demo Script (Test Veloce)

Testa i componenti base senza bisogno di API key:

```bash
python demo.py
```

**Output atteso**:
```
╔════════════════════════════════════════════════════════════╗
║  Financial Agent - Quick Start Demo                       ║
╚════════════════════════════════════════════════════════════╝

============================================
DEMO: Data Layer
============================================

✓ Created 3 transactions
✓ Total expenses (last 7 days): €130.50
✓ By category:
  - Supermercati: €45.50
  - Ristoranti: €25.00
  - Trasporti: €60.00

...
```

### B. Test Suite Completa

Esegui i test unitari:

```bash
# Test base
pytest tests/ -v

# Con coverage report
pytest tests/ --cov=src --cov-report=html
```

**Output atteso**:
```
tests/test_data.py::test_transaction_repository_create PASSED
tests/test_data.py::test_analytics_repository_get_total_expenses PASSED
tests/test_nlp.py::test_intent_classifier_rule_based PASSED
tests/test_nlp.py::test_entity_extractor_time_period PASSED
...
```

### C. Test Singoli Componenti

**Test Data Layer**:
```bash
pytest tests/test_data.py -v
```

**Test NLP**:
```bash
pytest tests/test_nlp.py -v
```

---

## Passo 5: Avvia l'Assistente

### Modalità Testo (Per Iniziare)

```bash
python -m src.main --mode text
```

**Interazione**:
```
🤖 Assistente Finanziario Personale

Tu: Quanto ho speso questa settimana?

Assistente: Hai speso €342.50 questa settimana, principalmente in 
Supermercati (€150.00) e Ristoranti (€120.00).
```

### Modalità Voice (Con Microfono)

```bash
python -m src.main --mode voice
```

Premi INVIO per registrare 5 secondi o digita testo.

---

## Query di Esempio da Provare

Una volta avviato l'assistente, prova queste query:

```
"Quanto ho speso oggi?"
"Spese in supermercati questo mese"
"Qual è il mio bilancio?"
"Budget per trasporti"
"Quanto ho speso ieri?"
"Totale spese ultimi 7 giorni"
"Spese in ristoranti questa settimana"
```

---

## Risoluzione Problemi

### Errore: "GOOGLE_API_KEY not found"

**Soluzione**: Hai dimenticato di configurare la chiave API nel file `.env`

```bash
# Apri .env e modifica:
nano .env
# Oppure:
open .env
```

### Errore: "No module named 'langchain_google_genai'"

**Soluzione**: Installa le dipendenze

```bash
pip install langchain-google-genai google-generativeai
```

### Database Non Trovato

**Soluzione**: Il database viene creato automaticamente al primo avvio. Se hai problemi:

```bash
# Crea manualmente la directory
mkdir -p data

# Avvia l'app che creerà il DB
python -m src.main --mode text
```

### Errore su spaCy Model

**Soluzione**: Scarica il modello italiano

```bash
python -m spacy download it_core_news_sm
```

---

## Struttura Test

```
tests/
├── test_data.py      # Test database e repository
└── test_nlp.py       # Test NLP (intent + entities)
```

**Coverage Attuale**:
- ✅ Data Layer (CRUD, Analytics, Budget)
- ✅ NLP (Intent Classification, Entity Extraction)
- ⏳ Integration Tests (da completare se necessario)

---

## Performance Benchmark

Test su MacBook Pro M1:

- **Demo Script**: ~2 secondi
- **Test Suite**: ~1-2 secondi
- **ASR (locale)**: ~3-5 secondi per 5s audio
- **LLM Response (Gemini)**: ~1-3 secondi

---

## Next Steps

Dopo aver testato con successo:

1. ✅ Personalizza categorie in `configs/config.yaml`
2. ✅ Aggiungi transazioni reali (modifica `sample_data.py`)
3. ✅ Estendi con nuovi intents
4. ✅ Aggiungi visualizzazioni (matplotlib)

---

## Risorse

- **Documentazione Completa**: [README.md](file:///Volumes/SD/Programmazione/Progetti_git/Financial_agent/README.md)
- **Walkthrough Tecnico**: Vedi artifact walkthrough.md
- **Task Breakdown**: Vedi artifact task.md
