#!/usr/bin/env python3
"""
Quick start demo for Financial Agent
This script demonstrates the basic functionality without requiring full setup
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from datetime import date, timedelta
from decimal import Decimal


def demo_data_layer():
    """Demonstrate data layer functionality"""
    print("=" * 60)
    print("DEMO: Data Layer")
    print("=" * 60)
    
    from data.models import init_db, get_session, Transaction, TransactionType
    from data.repository import TransactionRepository, AnalyticsRepository
    
    # Initialize in-memory database
    engine = init_db("sqlite:///:memory:")
    session = get_session(engine)
    
    # Create repositories
    trans_repo = TransactionRepository(session)
    analytics_repo = AnalyticsRepository(session)
    
    # Add sample transactions
    today = date.today()
    transactions = [
        Transaction(
            date=today,
            amount=Decimal("45.50"),
            category="Supermercati",
            merchant="Esselunga",
            type=TransactionType.EXPENSE
        ),
        Transaction(
            date=today - timedelta(days=1),
            amount=Decimal("25.00"),
            category="Ristoranti",
            merchant="Pizzeria Napoli",
            type=TransactionType.EXPENSE
        ),
        Transaction(
            date=today - timedelta(days=2),
            amount=Decimal("60.00"),
            category="Trasporti",
            merchant="Trenitalia",
            type=TransactionType.EXPENSE
        ),
    ]
    
    for t in transactions:
        trans_repo.create(t)
    
    # Query data
    week_ago = today - timedelta(days=7)
    total = analytics_repo.get_total_expenses(week_ago, today)
    by_category = analytics_repo.get_expenses_by_category(week_ago, today)
    
    print(f"\n✓ Created {len(transactions)} transactions")
    print(f"✓ Total expenses (last 7 days): €{total}")
    print(f"✓ By category:")
    for cat, amt in by_category.items():
        print(f"  - {cat}: €{amt}")
    
    session.close()


def demo_nlp():
    """Demonstrate NLP functionality"""
    print("\n" + "=" * 60)
    print("DEMO: NLP Components")
    print("=" * 60)
    
    from nlp.intent_classifier import IntentClassifier
    from nlp.entity_extractor import EntityExtractor
    
    classifier = IntentClassifier()
    extractor = EntityExtractor()
    
    # Test queries
    queries = [
        "Quanto ho speso questa settimana?",
        "Spese in supermercati",
        "Qual è il mio saldo?",
        "Budget per ristoranti"
    ]
    
    print("\nIntent Classification (rule-based):")
    for query in queries:
        result = classifier.classify(query, use_llm=False)
        print(f"\n  Query: '{query}'")
        print(f"  Intent: {result['intent'].value}")
        print(f"  Confidence: {result['confidence']:.2f}")
    
    print("\n\nEntity Extraction:")
    test_query = "Quanto ho speso in ristoranti questa settimana?"
    entities = extractor.extract(test_query)
    print(f"\n  Query: '{test_query}'")
    print(f"  Entities: {entities}")


def demo_asr():
    """Demonstrate ASR functionality (if dependencies available)"""
    print("\n" + "=" * 60)
    print("DEMO: ASR Module")
    print("=" * 60)
    
    try:
        from asr.whisper_handler import WhisperHandler
        print("\n✓ ASR module loaded successfully")
        print("  Note: To test ASR, use the main.py script with --mode voice")
        print("  This requires audio input and Whisper model download.")
    except ImportError as e:
        print(f"\n✗ ASR dependencies not fully installed: {e}")
        print("  Install with: pip install faster-whisper sounddevice soundfile")


def main():
    """Run all demos"""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  Financial Agent - Quick Start Demo                       ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    try:
        demo_data_layer()
        demo_nlp()
        demo_asr()
        
        print("\n" + "=" * 60)
        print("Demo completed successfully! ✓")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Configure .env file with your API keys")
        print("3. Run the full assistant: python -m src.main --mode text")
        print("\nFor more information, see README.md")
        
    except Exception as e:
        print(f"\n✗ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
