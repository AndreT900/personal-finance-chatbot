import pytest
from src.nlp.intent_classifier import IntentClassifier, Intent
from src.nlp.entity_extractor import EntityExtractor
from datetime import date


def test_intent_classifier_rule_based():
    """Test rule-based intent classification"""
    classifier = IntentClassifier(llm_provider="hybrid")
    
    # Test expense query
    result = classifier.classify("Quanto ho speso questa settimana?", use_llm=False)
    assert result["intent"] == Intent.QUERY_EXPENSES
    
    # Test balance query
    result = classifier.classify("Qual è il mio saldo?", use_llm=False)
    assert result["intent"] == Intent.QUERY_BALANCE
    
    # Test category query
    result = classifier.classify("Spese in supermercati", use_llm=False)
    assert result["intent"] == Intent.QUERY_CATEGORY
    
    # Test general conversation
    result = classifier.classify("Ciao!", use_llm=False)
    assert result["intent"] == Intent.GENERAL_CONVERSATION


def test_entity_extractor_time_period():
    """Test extracting time periods"""
    extractor = EntityExtractor()
    
    # Test "oggi"
    entities = extractor.extract("Quanto ho speso oggi?")
    assert "start_date" in entities
    assert entities["start_date"] == date.today()
    
    # Test "questa settimana"
    entities = extractor.extract("Spese di questa settimana")
    assert "start_date" in entities
    assert "end_date" in entities
    assert entities["time_period"] == "questa settimana"


def test_entity_extractor_category():
    """Test extracting categories"""
    extractor = EntityExtractor()
    
    # Direct category mention
    entities = extractor.extract("Quanto ho speso in supermercati?")
    assert entities.get("category") == "Supermercati"
    
    # Synonym
    entities = extractor.extract("Spese per la spesa alimentare")
    assert entities.get("category") == "Supermercati"
    
    # Restaurant
    entities = extractor.extract("Spese al ristorante")
    assert entities.get("category") == "Ristoranti"


def test_entity_extractor_amount():
    """Test extracting amounts"""
    extractor = EntityExtractor()
    
    # Euro symbol before
    entities = extractor.extract("Ho speso €50")
    assert entities.get("amount") == 50.0
    
    # Euro symbol after
    entities = extractor.extract("Ho pagato 100€")
    assert entities.get("amount") == 100.0
    
    # With decimals
    entities = extractor.extract("Totale 75.50 euro")
    assert entities.get("amount") == 75.50


def test_entity_validation():
    """Test entity validation"""
    extractor = EntityExtractor()
    
    # Empty entities should get defaults for expense queries
    entities = {}
    validated = extractor.validate_entities(entities, "query_expenses")
    
    assert "start_date" in validated
    assert "end_date" in validated
    assert validated["time_period"] == "questo mese"
