from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from .models import Transaction, Budget, TransactionType


class TransactionRepository:
    """Repository for Transaction CRUD operations"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, transaction: Transaction) -> Transaction:
        """Create a new transaction"""
        self.session.add(transaction)
        self.session.commit()
        self.session.refresh(transaction)
        return transaction

    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """Get transaction by ID"""
        return self.session.query(Transaction).filter(Transaction.id == transaction_id).first()

    def get_all(self) -> List[Transaction]:
        """Get all transactions"""
        return self.session.query(Transaction).order_by(Transaction.date.desc()).all()

    def get_by_date_range(
        self,
        start_date: date,
        end_date: date,
        transaction_type: Optional[TransactionType] = None
    ) -> List[Transaction]:
        """Get transactions within a date range"""
        query = self.session.query(Transaction).filter(
            and_(
                Transaction.date >= start_date,
                Transaction.date <= end_date
            )
        )
        
        if transaction_type:
            query = query.filter(Transaction.type == transaction_type)
        
        return query.order_by(Transaction.date.desc()).all()

    def get_by_category(
        self,
        category: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[Transaction]:
        """Get transactions by category"""
        query = self.session.query(Transaction).filter(Transaction.category == category)
        
        if start_date and end_date:
            query = query.filter(
                and_(
                    Transaction.date >= start_date,
                    Transaction.date <= end_date
                )
            )
        
        return query.order_by(Transaction.date.desc()).all()

    def delete(self, transaction_id: int) -> bool:
        """Delete a transaction"""
        transaction = self.get_by_id(transaction_id)
        if transaction:
            self.session.delete(transaction)
            self.session.commit()
            return True
        return False


class AnalyticsRepository:
    """Repository for analytics and aggregations"""

    def __init__(self, session: Session):
        self.session = session

    def get_total_expenses(
        self,
        start_date: date,
        end_date: date
    ) -> Decimal:
        """Get total expenses in a date range"""
        result = self.session.query(
            func.sum(Transaction.amount)
        ).filter(
            and_(
                Transaction.type == TransactionType.EXPENSE,
                Transaction.date >= start_date,
                Transaction.date <= end_date
            )
        ).scalar()
        
        return result if result else Decimal(0)

    def get_total_income(
        self,
        start_date: date,
        end_date: date
    ) -> Decimal:
        """Get total income in a date range"""
        result = self.session.query(
            func.sum(Transaction.amount)
        ).filter(
            and_(
                Transaction.type == TransactionType.INCOME,
                Transaction.date >= start_date,
                Transaction.date <= end_date
            )
        ).scalar()
        
        return result if result else Decimal(0)

    def get_balance(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Decimal:
        """Calculate balance (income - expenses)"""
        query = self.session.query(
            Transaction.type,
            func.sum(Transaction.amount).label('total')
        )
        
        if start_date and end_date:
            query = query.filter(
                and_(
                    Transaction.date >= start_date,
                    Transaction.date <= end_date
                )
            )
        
        results = query.group_by(Transaction.type).all()
        
        income = Decimal(0)
        expenses = Decimal(0)
        
        for trans_type, total in results:
            if trans_type == TransactionType.INCOME:
                income = total
            elif trans_type == TransactionType.EXPENSE:
                expenses = total
        
        return income - expenses

    def get_expenses_by_category(
        self,
        start_date: date,
        end_date: date
    ) -> Dict[str, Decimal]:
        """Get expenses grouped by category"""
        results = self.session.query(
            Transaction.category,
            func.sum(Transaction.amount).label('total')
        ).filter(
            and_(
                Transaction.type == TransactionType.EXPENSE,
                Transaction.date >= start_date,
                Transaction.date <= end_date
            )
        ).group_by(Transaction.category).all()
        
        return {category: total for category, total in results}

    def get_spending_trend(
        self,
        category: Optional[str] = None,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """Get daily spending trend"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        query = self.session.query(
            Transaction.date,
            func.sum(Transaction.amount).label('total')
        ).filter(
            and_(
                Transaction.type == TransactionType.EXPENSE,
                Transaction.date >= start_date,
                Transaction.date <= end_date
            )
        )
        
        if category:
            query = query.filter(Transaction.category == category)
        
        results = query.group_by(Transaction.date).order_by(Transaction.date).all()
        
        return [
            {"date": str(trans_date), "amount": float(total)}
            for trans_date, total in results
        ]


class BudgetRepository:
    """Repository for Budget operations"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, budget: Budget) -> Budget:
        """Create a new budget"""
        self.session.add(budget)
        self.session.commit()
        self.session.refresh(budget)
        return budget

    def get_by_category(self, category: str) -> Optional[Budget]:
        """Get budget by category"""
        return self.session.query(Budget).filter(Budget.category == category).first()

    def get_all(self) -> List[Budget]:
        """Get all budgets"""
        return self.session.query(Budget).all()

    def update_limit(self, category: str, new_limit: Decimal) -> Optional[Budget]:
        """Update budget limit"""
        budget = self.get_by_category(category)
        if budget:
            budget.monthly_limit = new_limit
            self.session.commit()
            self.session.refresh(budget)
        return budget

    def get_budget_status(self, category: str, month: Optional[int] = None, year: Optional[int] = None) -> Dict[str, Any]:
        """Get budget status for a category in a specific month"""
        budget = self.get_by_category(category)
        if not budget:
            return {}
        
        # Default to current month
        if not month or not year:
            now = datetime.now()
            month = now.month
            year = now.year
        
        # Calculate total spent in the month
        total_spent = self.session.query(
            func.sum(Transaction.amount)
        ).filter(
            and_(
                Transaction.category == category,
                Transaction.type == TransactionType.EXPENSE,
                extract('month', Transaction.date) == month,
                extract('year', Transaction.date) == year
            )
        ).scalar()
        
        spent = total_spent if total_spent else Decimal(0)
        remaining = budget.monthly_limit - spent
        percentage = (spent / budget.monthly_limit * 100) if budget.monthly_limit > 0 else 0
        
        return {
            "category": category,
            "limit": float(budget.monthly_limit),
            "spent": float(spent),
            "remaining": float(remaining),
            "percentage": float(percentage),
            "is_over_budget": spent > budget.monthly_limit
        }
