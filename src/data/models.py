from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, Integer, String, Numeric, Date, Enum, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import enum

Base = declarative_base()


class TransactionType(enum.Enum):
    """Transaction type enumeration"""
    INCOME = "income"
    EXPENSE = "expense"


class Transaction(Base):
    """Transaction model representing financial operations"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    category = Column(String(50), nullable=False, index=True)
    merchant = Column(String(100), nullable=True)
    description = Column(String(255), nullable=True)
    type = Column(Enum(TransactionType), nullable=False, default=TransactionType.EXPENSE)

    def __repr__(self):
        return f"<Transaction(id={self.id}, date={self.date}, amount={self.amount}, category={self.category})>"

    def to_dict(self):
        """Convert to dictionary for serialization"""
        return {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "amount": float(self.amount) if self.amount else 0.0,
            "category": self.category,
            "merchant": self.merchant,
            "description": self.description,
            "type": self.type.value if self.type else None
        }


class Budget(Base):
    """Budget model for category spending limits"""
    __tablename__ = "budget"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String(50), unique=True, nullable=False, index=True)
    monthly_limit = Column(Numeric(10, 2), nullable=False)

    def __repr__(self):
        return f"<Budget(category={self.category}, limit={self.monthly_limit})>"

    def to_dict(self):
        """Convert to dictionary for serialization"""
        return {
            "id": self.id,
            "category": self.category,
            "monthly_limit": float(self.monthly_limit) if self.monthly_limit else 0.0
        }


def get_engine(database_url: str):
    """Create database engine"""
    return create_engine(database_url, echo=False)


def get_session(engine):
    """Create database session"""
    Session = sessionmaker(bind=engine)
    return Session()


def init_db(database_url: str):
    """Initialize database and create tables"""
    engine = get_engine(database_url)
    Base.metadata.create_all(engine)
    return engine
