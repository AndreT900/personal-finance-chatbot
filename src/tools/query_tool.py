from typing import Optional, Dict, Any
from datetime import date, datetime
from decimal import Decimal
from langchain.tools import tool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)


class QueryExpensesInput(BaseModel):
    """Input for query_expenses tool"""
    start_date: str = Field(description="Start date in ISO format (YYYY-MM-DD)")
    end_date: str = Field(description="End date in ISO format (YYYY-MM-DD)")
    category: Optional[str] = Field(default=None, description="Optional category filter")


class QueryBudgetInput(BaseModel):
    """Input for query_budget tool"""
    category: str = Field(description="Budget category to query")


class FinancialTools:
    """LangChain tools for financial queries"""
    
    def __init__(self, session):
        """Initialize with database session"""
        from ..data.repository import TransactionRepository, AnalyticsRepository, BudgetRepository
        
        self.session = session
        self.transaction_repo = TransactionRepository(session)
        self.analytics_repo = AnalyticsRepository(session)
        self.budget_repo = BudgetRepository(session)
    
    def get_tools(self):
        """Get list of LangChain tools"""
        return [
            self._create_query_expenses_tool(),
            self._create_query_balance_tool(),
            self._create_query_category_tool(),
            self._create_query_budget_tool()
        ]
    
    def _create_query_expenses_tool(self):
        """Create query expenses tool"""
        @tool("query_expenses", args_schema=QueryExpensesInput)
        def query_expenses(start_date: str, end_date: str, category: Optional[str] = None) -> Dict[str, Any]:
            """
            Query expenses within a date range, optionally filtered by category.
            
            Args:
                start_date: Start date in ISO format (YYYY-MM-DD)
                end_date: End date in ISO format (YYYY-MM-DD)
                category: Optional category filter
                
            Returns:
                Dictionary with total expenses and breakdown
            """
            try:
                start = datetime.fromisoformat(start_date).date()
                end = datetime.fromisoformat(end_date).date()
                
                if category:
                    transactions = self.transaction_repo.get_by_category(category, start, end)
                    total = sum(float(t.amount) for t in transactions)
                    
                    return {
                        "category": category,
                        "total": total,
                        "count": len(transactions),
                        "start_date": start_date,
                        "end_date": end_date
                    }
                else:
                    total = float(self.analytics_repo.get_total_expenses(start, end))
                    by_category = self.analytics_repo.get_expenses_by_category(start, end)
                    
                    return {
                        "total": total,
                        "by_category": {cat: float(amt) for cat, amt in by_category.items()},
                        "start_date": start_date,
                        "end_date": end_date
                    }
            except Exception as e:
                logger.error(f"Error querying expenses: {e}")
                return {"error": str(e)}
        
        return query_expenses
    
    def _create_query_balance_tool(self):
        """Create query balance tool"""
        @tool("query_balance")
        def query_balance(start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
            """
            Query current balance (income - expenses).
            
            Args:
                start_date: Optional start date in ISO format
                end_date: Optional end date in ISO format
                
            Returns:
                Dictionary with balance information
            """
            try:
                start = datetime.fromisoformat(start_date).date() if start_date else None
                end = datetime.fromisoformat(end_date).date() if end_date else None
                
                income = float(self.analytics_repo.get_total_income(start, end) if start and end else Decimal(0))
                expenses = float(self.analytics_repo.get_total_expenses(start, end) if start and end else Decimal(0))
                balance = float(self.analytics_repo.get_balance(start, end))
                
                return {
                    "balance": balance,
                    "income": income,
                    "expenses": expenses,
                    "start_date": start_date,
                    "end_date": end_date
                }
            except Exception as e:
                logger.error(f"Error querying balance: {e}")
                return {"error": str(e)}
        
        return query_balance
    
    def _create_query_category_tool(self):
        """Create query by category tool"""
        @tool("query_category")
        def query_category(category: str, start_date: str, end_date: str) -> Dict[str, Any]:
            """
            Query spending for a specific category.
            
            Args:
                category: Category name
                start_date: Start date in ISO format
                end_date: End date in ISO format
                
            Returns:
                Dictionary with category spending details
            """
            try:
                start = datetime.fromisoformat(start_date).date()
                end = datetime.fromisoformat(end_date).date()
                
                transactions = self.transaction_repo.get_by_category(category, start, end)
                total = sum(float(t.amount) for t in transactions)
                
                # Get top merchants
                merchants = {}
                for t in transactions:
                    if t.merchant:
                        merchants[t.merchant] = merchants.get(t.merchant, 0) + float(t.amount)
                
                top_merchants = sorted(merchants.items(), key=lambda x: x[1], reverse=True)[:5]
                
                return {
                    "category": category,
                    "total": total,
                    "count": len(transactions),
                    "top_merchants": [{"name": m[0], "amount": m[1]} for m in top_merchants],
                    "start_date": start_date,
                    "end_date": end_date
                }
            except Exception as e:
                logger.error(f"Error querying category: {e}")
                return {"error": str(e)}
        
        return query_category
    
    def _create_query_budget_tool(self):
        """Create query budget tool"""
        @tool("query_budget", args_schema=QueryBudgetInput)
        def query_budget(category: str) -> Dict[str, Any]:
            """
            Query budget status for a category.
            
            Args:
                category: Budget category
                
            Returns:
                Dictionary with budget status
            """
            try:
                status = self.budget_repo.get_budget_status(category)
                if not status:
                    return {"error": f"No budget found for category: {category}"}
                return status
            except Exception as e:
                logger.error(f"Error querying budget: {e}")
                return {"error": str(e)}
        
        return query_budget
