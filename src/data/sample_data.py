import random
from datetime import datetime, timedelta, date
from decimal import Decimal
from typing import List
from .models import Transaction, Budget, TransactionType, get_session, init_db


# Sample data for realistic transactions
CATEGORIES = [
    "Supermercati",
    "Ristoranti",
    "Trasporti",
    "Bollette",
    "Intrattenimento",
    "Salute",
    "Abbigliamento",
    "Altro"
]

MERCHANTS = {
    "Supermercati": ["Esselunga", "Conad", "Carrefour", "Lidl", "MD"],
    "Ristoranti": ["Trattoria da Mario", "Pizzeria Napoli", "Sushi Bar", "Mc Donald's", "Burger King"],
    "Trasporti": ["Trenitalia", "ATM Milano", "Eni Station", "IP", "Q8"],
    "Bollette": ["Enel Energia", "A2A", "TIM", "Vodafone", "Acquedotto"],
    "Intrattenimento": ["Cinema Odeon", "Netflix", "Spotify", "Amazon Prime", "Steam"],
    "Salute": ["Farmacia Centrale", "Dr. Rossi", "Palestra FitZone", "Yoga Studio"],
    "Abbigliamento": ["Zara", "H&M", "Nike Store", "Decathlon", "Benetton"],
    "Altro": ["Amazon", "IKEA", "Mediaworld", "Edicola", "Tabacchi"]
}

EXPENSE_RANGES = {
    "Supermercati": (15, 80),
    "Ristoranti": (20, 60),
    "Trasporti": (5, 40),
    "Bollette": (30, 150),
    "Intrattenimento": (10, 50),
    "Salute": (15, 100),
    "Abbigliamento": (25, 120),
    "Altro": (10, 100)
}

BUDGETS = {
    "Supermercati": 400,
    "Ristoranti": 300,
    "Trasporti": 200,
    "Bollette": 250,
    "Intrattenimento": 150,
    "Salute": 200,
    "Abbigliamento": 150,
    "Altro": 200
}


def generate_sample_transactions(num_transactions: int = 100, days_back: int = 90) -> List[Transaction]:
    """Generate sample transactions for testing"""
    transactions = []
    end_date = date.today()
    start_date = end_date - timedelta(days=days_back)
    
    for _ in range(num_transactions):
        # Random date within range
        days_offset = random.randint(0, days_back)
        transaction_date = end_date - timedelta(days=days_offset)
        
        # 90% expenses, 10% income
        trans_type = TransactionType.EXPENSE if random.random() < 0.9 else TransactionType.INCOME
        
        if trans_type == TransactionType.EXPENSE:
            category = random.choice(CATEGORIES)
            min_amount, max_amount = EXPENSE_RANGES[category]
            amount = Decimal(str(round(random.uniform(min_amount, max_amount), 2)))
            merchant = random.choice(MERCHANTS[category])
            description = f"Pagamento presso {merchant}"
        else:
            category = "Stipendio"
            amount = Decimal(str(round(random.uniform(1500, 3000), 2)))
            merchant = "Datore di Lavoro"
            description = "Accredito stipendio"
        
        transaction = Transaction(
            date=transaction_date,
            amount=amount,
            category=category,
            merchant=merchant,
            description=description,
            type=trans_type
        )
        transactions.append(transaction)
    
    return transactions


def generate_sample_budgets() -> List[Budget]:
    """Generate sample budgets for all categories"""
    budgets = []
    for category, limit in BUDGETS.items():
        budget = Budget(
            category=category,
            monthly_limit=Decimal(str(limit))
        )
        budgets.append(budget)
    return budgets


def populate_database(database_url: str, num_transactions: int = 100):
    """Initialize database and populate with sample data"""
    # Initialize database
    engine = init_db(database_url)
    session = get_session(engine)
    
    try:
        # Check if data already exists
        existing_transactions = session.query(Transaction).count()
        if existing_transactions > 0:
            print(f"Database already contains {existing_transactions} transactions. Skipping population.")
            return
        
        # Generate and insert transactions
        transactions = generate_sample_transactions(num_transactions)
        session.add_all(transactions)
        
        # Generate and insert budgets
        budgets = generate_sample_budgets()
        session.add_all(budgets)
        
        session.commit()
        print(f"Successfully populated database with {num_transactions} transactions and {len(budgets)} budgets.")
        
    except Exception as e:
        session.rollback()
        print(f"Error populating database: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    # For testing purposes
    database_url = "sqlite:///data/financial.db"
    populate_database(database_url, num_transactions=150)
