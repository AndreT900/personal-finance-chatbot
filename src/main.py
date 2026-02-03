import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.data.models import get_engine, get_session, init_db
from src.data.sample_data import populate_database
from src.agents.financial_graph import FinancialAssistantGraph
from src.asr.whisper_handler import WhisperHandler

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Rich console for pretty output
console = Console()


def load_config():
    """Load configuration from config.yaml and .env"""
    # Load environment variables
    load_dotenv()
    
    # Load YAML config
    config_path = Path(__file__).parent.parent / "configs" / "config.yaml"
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Expand environment variables in config
    def expand_env_vars(obj):
        if isinstance(obj, dict):
            return {k: expand_env_vars(v) for k, v in obj.items()}
        elif isinstance(obj, str) and obj.startswith("${") and obj.endswith("}"):
            parts = obj[2:-1].split(":")
            env_var = parts[0]
            default = parts[1] if len(parts) > 1 else None
            return os.getenv(env_var, default)
        else:
            return obj
    
    return expand_env_vars(config)


def init_database(config):
    """Initialize and populate database"""
    db_url = config['database']['url']
    
    # Check if database exists
    db_path = Path(db_url.replace("sqlite:///", ""))
    
    if not db_path.exists():
        console.print("[yellow]Database not found. Creating and populating...[/yellow]")
        engine = init_db(db_url)
        populate_database(db_url, num_transactions=150)
        console.print("[green]✓ Database initialized successfully[/green]")
    else:
        console.print("[green]✓ Database found[/green]")
    
    return get_engine(db_url)


def run_text_mode(assistant: FinancialAssistantGraph):
    """Run assistant in text-only mode"""
    console.print(Panel.fit(
        "[bold cyan]🤖 Assistente Finanziario Personale[/bold cyan]\n\n"
        "Modalità: Solo Testo\n"
        "Digita 'esci' o 'quit' per uscire",
        border_style="cyan"
    ))
    
    while True:
        try:
            # Get user input
            user_input = console.input("\n[bold green]Tu:[/bold green] ").strip()
            
            if user_input.lower() in ['esci', 'quit', 'exit']:
                console.print("[yellow]Arrivederci! 👋[/yellow]")
                break
            
            if not user_input:
                continue
            
            # Process input
            with console.status("[bold blue]Sto pensando...[/bold blue]"):
                response = assistant.chat(user_input)
            
            # Display response
            console.print("[bold cyan]Assistente:[/bold cyan]")
            console.print(Markdown(response))
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Arrivederci! 👋[/yellow]")
            break
        except Exception as e:
            console.print(f"[bold red]Errore:[/bold red] {e}")
            logger.exception("Error processing input")


def run_voice_mode(assistant: FinancialAssistantGraph, asr_config: dict):
    """Run assistant in voice mode"""
    console.print(Panel.fit(
        "[bold cyan]🤖 Assistente Finanziario Personale[/bold cyan]\n\n"
        "Modalità: Vocale\n"
        "Premi INVIO per registrare (5 secondi)\n"
        "Digita il testo direttamente per usare modalità testo\n"
        "Digita 'esci' per uscire",
        border_style="cyan"
    ))
    
    # Initialize Whisper
    asr_provider = asr_config['provider']
    whisper_config = asr_config.get('whisper', {})
    
    try:
        whisper = WhisperHandler(
            provider=asr_provider,
            model_size=whisper_config.get('model_size', 'base'),
            language=whisper_config.get('language', 'it')
        )
        console.print(f"[green]✓ ASR inizializzato ({asr_provider})[/green]")
    except Exception as e:
        console.print(f"[red]✗ Errore inizializzazione ASR: {e}[/red]")
        console.print("[yellow]Passaggio a modalità solo testo[/yellow]")
        return run_text_mode(assistant)
    
    while True:
        try:
            # Get input
            user_input = console.input("\n[bold green]Tu (INVIO=mic, testo=scrivi):[/bold green] ").strip()
            
            if user_input.lower() in ['esci', 'quit', 'exit']:
                console.print("[yellow]Arrivederci! 👋[/yellow]")
                break
            
            # If empty, record from microphone
            if not user_input:
                console.print("[yellow]🎤 Registrazione... (5 secondi)[/yellow]")
                try:
                    user_input = whisper.transcribe_from_microphone(duration=5)
                    console.print(f"[dim]Trascrizione: {user_input}[/dim]")
                except Exception as e:
                    console.print(f"[red]Errore registrazione: {e}[/red]")
                    continue
            
            if not user_input:
                continue
            
            # Process input
            with console.status("[bold blue]Sto pensando...[/bold blue]"):
                response = assistant.chat(user_input)
            
            # Display response
            console.print("[bold cyan]Assistente:[/bold cyan]")
            console.print(Markdown(response))
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Arrivederci! 👋[/yellow]")
            break
        except Exception as e:
            console.print(f"[bold red]Errore:[/bold red] {e}")
            logger.exception("Error processing input")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Assistente Finanziario Personale")
    parser.add_argument('--mode', choices=['text', 'voice'], default='text',
                       help="Modalità di interazione (default: text)")
    args = parser.parse_args()
    
    try:
        # Load configuration
        config = load_config()
        
        # Initialize database
        engine = init_database(config)
        session = get_session(engine)
        
        # Initialize assistant
        llm_provider = config['llm']['provider']
        console.print(f"[blue]Inizializzazione assistente (LLM: {llm_provider})...[/blue]")
        
        assistant = FinancialAssistantGraph(
            database_session=session,
            llm_provider=llm_provider
        )
        
        console.print("[green]✓ Assistente pronto![/green]\n")
        
        # Run in selected mode
        if args.mode == 'voice':
            run_voice_mode(assistant, config['asr'])
        else:
            run_text_mode(assistant)
        
    except Exception as e:
        console.print(f"[bold red]Errore fatale:[/bold red] {e}")
        logger.exception("Fatal error")
        sys.exit(1)
    finally:
        if 'session' in locals():
            session.close()


if __name__ == "__main__":
    main()
