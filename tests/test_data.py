import pytest
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.data.models import Base, Transaction, Budget, TransactionType
from src.data.repository import TransactionRepository, AnalyticsRepository, BudgetRepository


@pytest.fixture
def db_session():
    """Create in-memory database for testing"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Add sample data
    today = date.today()
    transactions = [
        Transaction(date=today, amount=Decimal("50.00"), category="Supermercati", 
                   merchant="Esselunga", type=TransactionType.EXPENSE),
        Transaction(date=today - timedelta(days=1), amount=Decimal("30.00"), 
                   category="Ristoranti", merchant="Pizzeria", type=TransactionType.EXPENSE),
        Transaction(date=today - timedelta(days=7), amount=Decimal("100.00"), 
                   category="Supermercati", merchant="Conad", type=TransactionType.EXPENSE),
    ]
    
    budgets = [
        Budget(category="Supermercati", monthly_limit=Decimal("400.00")),
        Budget(category="Ristoranti", monthly_limit=Decimal("300.00")),
    ]
    
    session.add_all(transactions + budgets)
    session.commit()
    
    yield session
    
    session.close()


def test_transaction_repository_create(db_session):
    """Test creating a transaction"""
    repo = TransactionRepository(db_session)
    
    transaction = Transaction(
        date=date.today(),
        amount=Decimal("25.50"),
        category="Trasporti",
        merchant="Trenitalia",
        type=TransactionType.EXPENSE
    )
    
    created = repo.create(transaction)
    
    assert created.id is not None
    assert created.amount == Decimal("25.50")
    assert created.category == "Trasporti"


def test_transaction_repository_get_by_date_range(db_session):
    """Test querying transactions by date range"""
    repo = TransactionRepository(db_session)
    
    today = date.today()
    start_date = today - timedelta(days=7)
    
    transactions = repo.get_by_date_range(start_date, today)
    
    assert len(transactions) >= 2


def test_analytics_repository_get_total_expenses(db_session):
    """Test calculating total expenses"""
    repo = AnalyticsRepository(db_session)
    
    today = date.today()
    start_date = today - timedelta(days=7)
    
    total = repo.get_total_expenses(start_date, today)
    
    assert total >= Decimal("150.00")  # 50 + 30 + 100


def test_analytics_repository_get_expenses_by_category(db_session):
    """Test getting expenses grouped by category"""
    repo = AnalyticsRepository(db_session)
    
    today = date.today()
    start_date = today - timedelta(days=7)
    
    expenses = repo.get_expenses_by_category(start_date, today)
    
    assert "Supermercati" in expenses
    assert "Ristoranti" in expenses
    assert expenses["Supermercati"] >= Decimal("150.00")


def test_budget_repository_get_budget_status(db_session):
    """Test getting budget status"""
    repo = BudgetRepository(db_session)
    
    status = repo.get_budget_status("Supermercati")
    
    assert status["category"] == "Supermercati"
    assert status["limit"] == 400.00
    assert "spent" in status
    assert "remaining" in status
    assert "percentage" in status
