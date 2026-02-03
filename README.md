# Financial Agent - Multimodal Virtual Assistant for Personal Finance

A sophisticated multimodal virtual assistant for personal finance management, powered by LangGraph and modern AI technologies.

## Features

- 🦅 **Multimodal Input**: Support for both text and voice input (Italian)
- 🧠 **Intelligent NLU**: Intent classification and entity extraction for financial queries
- 💰 **Financial Management**: Track expenses, income, budgets, and balances
- 🤖 **LangGraph Orchestration**: State-of-the-art conversation flow management
- 🗣️ **ASR Support**: Local (faster-whisper) or OpenAI Whisper
- ⚡ **Flexible LLM**: Powered by **Google Gemini 2.5 Flash** (default) or OpenAI GPT-4

## Architecture

```mermaid
graph TD
    A[User Input] -->|Audio| B[Whisper ASR]
    A -->|Text| C[Input Processor]
    B --> C
    C --> D[LangGraph State Machine]
    D --> E[Intent Classifier]
    E --> F[Entity Extractor]
    F --> G{Requires Data?}
    G -->|Yes| H[Query Financial DB]
    G -->|No| I[Generate Response]
    H --> I
    I --> J[Response Generator (Gemini)]
    J --> K[Output]
```

## Installation

### Prerequisites

- Python 3.9+
- pip

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/finbot-gemini.git
cd finbot-gemini
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

## Configuration

Edit `.env` to configure:

- **GOOGLE_API_KEY**: Your Google Gemini API key (Required)
- **ASR_PROVIDER**: `local` (default) or `openai`
- **LLM_PROVIDER**: `gemini` (default), `openai`, or `hybrid`
- **DATABASE_URL**: SQLite database path

See `configs/config.yaml` for detailed configuration options.

## Usage

### Text Mode (Default)

```bash
python -m src.main --mode text
```

Interactive text-based conversation with the assistant.

### Voice Mode

```bash
python -m src.main --mode voice
```

Press ENTER to record 5 seconds of audio, or type text directly.

### Example Queries (Italian)

- "Quanto ho speso questa settimana?"
- "Spese in ristoranti questo mese"
- "Qual è il mio saldo?"
- "Budget rimanente per supermercati"
- "Quanto ho speso ieri?"

## Development

### Project Structure

```
finbot-gemini/
├── src/
│   ├── asr/              # Speech-to-text module
│   ├── nlp/              # Intent & entity extraction
│   ├── data/             # Database models & repositories
│   ├── agents/           # LangGraph state machine
│   ├── tools/            # LangChain tools
│   └── main.py           # Entry point
├── tests/                # Test suite
├── configs/              # Configuration files
├── data/                 # Database storage
└── requirements.txt      # Python dependencies
```

### Running Tests

```bash
pytest tests/ -v
```

## Technologies

- **LangGraph**: Conversation orchestration
- **Google Gemini**: LLM for reasoning and generation
- **LangChain**: Tool integration
- **SQLAlchemy**: Database ORM
- **Faster-Whisper**: Local ASR
- **Rich**: Terminal UI

## Supported Intents

- `query_balance`: Check financial balance
- `query_expenses`: Query spending in a time period
- `query_category`: Analyze spending by category
- `query_budget`: Check budget status
- `general_conversation`: Chitchat

## Sample Data

The system automatically generates 150 realistic Italian financial transactions on first run.

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- Built with LangGraph for state management
- Powered by Google DeepMind's Gemini models
- Inspired by modern conversational AI practices
