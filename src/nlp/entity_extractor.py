from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta, date
import re
import logging

logger = logging.getLogger(__name__)


class EntityExtractor:
    """Extract entities from financial queries"""
    
    def __init__(self):
        """Initialize entity extractor"""
        # Italian time expressions
        self.time_patterns = {
            "oggi": lambda: (date.today(), date.today()),
            "ieri": lambda: self._get_date_range_days_ago(1),
            "settimana": lambda: self._get_current_week(),
            "questa settimana": lambda: self._get_current_week(),
            "mese": lambda: self._get_current_month(),
            "questo mese": lambda: self._get_current_month(),
            "anno": lambda: self._get_current_year(),
            "quest'anno": lambda: self._get_current_year(),
            "ultimi 7 giorni": lambda: self._get_last_n_days(7),
            "ultimi 30 giorni": lambda: self._get_last_n_days(30),
        }
        
        # Categories (Italian)
        self.categories = [
            "Supermercati",
            "Ristoranti",
            "Trasporti",
            "Bollette",
            "Intrattenimento",
            "Salute",
            "Abbigliamento",
            "Altro"
        ]
    
    def extract(self, text: str, intent: str = None) -> Dict[str, Any]:
        """
        Extract entities from text
        
        Args:
            text: Input text
            intent: Classified intent (optional, helps with extraction)
            
        Returns:
            Dictionary of extracted entities
        """
        entities = {}
        text_lower = text.lower()
        
        # Extract time period
        time_entity = self._extract_time_period(text_lower)
        if time_entity:
            entities.update(time_entity)
        
        # Extract category
        category = self._extract_category(text_lower)
        if category:
            entities["category"] = category
        
        # Extract amount
        amount = self._extract_amount(text_lower)
        if amount:
            entities["amount"] = amount
        
        return entities
    
    def _extract_time_period(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract time period from text"""
        for pattern, date_func in self.time_patterns.items():
            if pattern in text:
                start_date, end_date = date_func()
                return {
                    "start_date": start_date,
                    "end_date": end_date,
                    "time_period": pattern
                }
        
        # Check for specific date mentions (e.g., "15 gennaio")
        date_match = self._extract_specific_date(text)
        if date_match:
            return date_match
        
        # Default to current month if no time period found
        return None
    
    def _extract_specific_date(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract specific dates from text (e.g., '15 gennaio', '01/02/2024')"""
        # Italian months
        months = {
            "gennaio": 1, "febbraio": 2, "marzo": 3, "aprile": 4,
            "maggio": 5, "giugno": 6, "luglio": 7, "agosto": 8,
            "settembre": 9, "ottobre": 10, "novembre": 11, "dicembre": 12
        }
        
        # Pattern: "15 gennaio" or "15 gennaio 2024"
        for month_name, month_num in months.items():
            pattern = rf"(\d{{1,2}})\s+{month_name}(\s+(\d{{4}}))?"
            match = re.search(pattern, text)
            if match:
                day = int(match.group(1))
                year = int(match.group(3)) if match.group(3) else datetime.now().year
                try:
                    specific_date = date(year, month_num, day)
                    return {
                        "start_date": specific_date,
                        "end_date": specific_date,
                        "time_period": f"{day} {month_name}"
                    }
                except ValueError:
                    continue
        
        # Pattern: "01/02/2024" or "01-02-2024"
        date_pattern = r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})"
        match = re.search(date_pattern, text)
        if match:
            try:
                day, month, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
                specific_date = date(year, month, day)
                return {
                    "start_date": specific_date,
                    "end_date": specific_date,
                    "time_period": specific_date.isoformat()
                }
            except ValueError:
                pass
        
        return None
    
    def _extract_category(self, text: str) -> Optional[str]:
        """Extract category from text"""
        text_lower = text.lower()
        
        # Direct category matches
        for category in self.categories:
            if category.lower() in text_lower:
                return category
        
        # Partial matches and synonyms
        category_synonyms = {
            "Supermercati": ["supermercato", "spesa", "alimentari"],
            "Ristoranti": ["ristorante", "pizza", "pizzeria", "mangiare fuori"],
            "Trasporti": ["trasporto", "benzina", "treno", "metro", "autobus"],
            "Bollette": ["bolletta", "luce", "gas", "acqua", "internet", "telefono"],
            "Intrattenimento": ["cinema", "netflix", "spotify", "svago"],
            "Salute": ["farmacia", "medico", "dottore", "palestra"],
            "Abbigliamento": ["vestiti", "scarpe", "abbigliamento"],
        }
        
        for category, synonyms in category_synonyms.items():
            if any(syn in text_lower for syn in synonyms):
                return category
        
        return None
    
    def _extract_amount(self, text: str) -> Optional[float]:
        """Extract monetary amount from text"""
        # Pattern: "€50", "50 euro", "50€", "50.50 euro"
        patterns = [
            r"€\s*(\d+(?:[.,]\d+)?)",  # €50 or € 50
            r"(\d+(?:[.,]\d+)?)\s*€",  # 50€
            r"(\d+(?:[.,]\d+)?)\s*euro",  # 50 euro
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                amount_str = match.group(1).replace(",", ".")
                try:
                    return float(amount_str)
                except ValueError:
                    continue
        
        return None
    
    # Helper methods for date ranges
    def _get_date_range_days_ago(self, days: int) -> tuple:
        """Get date range for N days ago"""
        target_date = date.today() - timedelta(days=days)
        return (target_date, target_date)
    
    def _get_current_week(self) -> tuple:
        """Get current week date range (Monday to today)"""
        today = date.today()
        start_of_week = today - timedelta(days=today.weekday())
        return (start_of_week, today)
    
    def _get_current_month(self) -> tuple:
        """Get current month date range"""
        today = date.today()
        start_of_month = date(today.year, today.month, 1)
        return (start_of_month, today)
    
    def _get_current_year(self) -> tuple:
        """Get current year date range"""
        today = date.today()
        start_of_year = date(today.year, 1, 1)
        return (start_of_year, today)
    
    def _get_last_n_days(self, n: int) -> tuple:
        """Get last N days range"""
        today = date.today()
        start_date = today - timedelta(days=n - 1)
        return (start_date, today)
    
    def validate_entities(self, entities: Dict[str, Any], intent: str) -> Dict[str, Any]:
        """
        Validate extracted entities for a given intent
        
        Args:
            entities: Extracted entities
            intent: Intent type
            
        Returns:
            Validated entities with defaults filled in
        """
        validated = entities.copy()
        
        # Add default time period if not present
        if "start_date" not in validated and intent in ["query_expenses", "query_category"]:
            # Default to current month
            start_date, end_date = self._get_current_month()
            validated["start_date"] = start_date
            validated["end_date"] = end_date
            validated["time_period"] = "questo mese"
        
        return validated
