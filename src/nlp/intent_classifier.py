from typing import Dict, List, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class Intent(str, Enum):
    """Intent types for financial queries"""
    QUERY_BALANCE = "query_balance"
    QUERY_EXPENSES = "query_expenses"
    QUERY_CATEGORY = "query_category"
    QUERY_BUDGET = "query_budget"
    GENERAL_CONVERSATION = "general_conversation"
    UNKNOWN = "unknown"


class IntentClassifier:
    """Classify user intent from text input"""
    
    def __init__(self, llm_provider: str = "hybrid", confidence_threshold: float = 0.7):
        """
        Initialize intent classifier
        
        Args:
            llm_provider: 'openai', 'ollama', or 'hybrid'
            confidence_threshold: Minimum confidence for classification
        """
        self.llm_provider = llm_provider
        self.confidence_threshold = confidence_threshold
        
        # Intent patterns (fallback for rule-based classification)
        self.intent_patterns = {
            Intent.QUERY_BALANCE: [
                "saldo", "bilancio", "quanto ho", "disponibile", "balance"
            ],
            Intent.QUERY_EXPENSES: [
                "speso", "spese", "uscite", "pagato", "costi", "expenses"
            ],
            Intent.QUERY_CATEGORY: [
                "categoria", "supermercati", "ristoranti", "trasporti",
                "bollette", "intrattenimento", "salute", "abbigliamento"
            ],
            Intent.QUERY_BUDGET: [
                "budget", "limite", "rimanente", "superato", "quanto posso spendere"
            ]
        }
    
    def classify(self, text: str, use_llm: bool = True) -> Dict[str, any]:
        """
        Classify intent from text
        
        Args:
            text: Input text to classify
            use_llm: Whether to use LLM for classification
            
        Returns:
            Dict with intent, confidence, and reasoning
        """
        text_lower = text.lower()
        
        # Try LLM-based classification if enabled
        if use_llm:
            try:
                return self._classify_with_llm(text)
            except Exception as e:
                logger.warning(f"LLM classification failed, falling back to rule-based: {e}")
        
        # Fallback to rule-based classification
        return self._classify_rule_based(text_lower)
    
    def _classify_with_llm(self, text: str) -> Dict[str, any]:
        """Classify using LLM (simplified for now - will integrate with LangChain)"""
        from langchain_core.prompts import ChatPromptTemplate
        import os
        
        # Initialize LLM based on provider
        if self.llm_provider == "gemini" or self.llm_provider == "hybrid":
            from langchain_google_genai import ChatGoogleGenerativeAI
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("GOOGLE_API_KEY required for Gemini classification")
            llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                temperature=0,
                google_api_key=api_key,
                convert_system_message_to_human=True
            )
        else:
            from langchain_openai import ChatOpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY required for LLM classification")
            llm = ChatOpenAI(temperature=0, model="gpt-4-turbo-preview")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a financial assistant intent classifier. 
Classify the user's query into one of these intents:
- query_balance: User wants to know their balance or financial status
- query_expenses: User wants to know how much they spent
- query_category: User wants expenses broken down by category
- query_budget: User wants to know about budget limits or remaining budget
- general_conversation: General chitchat or greetings

Respond with ONLY the intent name, nothing else."""),
            ("user", "{text}")
        ])
        
        chain = prompt | llm
        response = chain.invoke({"text": text})
        intent_str = response.content.strip().lower()
        
        # Map to Intent enum
        intent_mapping = {
            "query_balance": Intent.QUERY_BALANCE,
            "query_expenses": Intent.QUERY_EXPENSES,
            "query_category": Intent.QUERY_CATEGORY,
            "query_budget": Intent.QUERY_BUDGET,
            "general_conversation": Intent.GENERAL_CONVERSATION
        }
        
        intent = intent_mapping.get(intent_str, Intent.UNKNOWN)
        
        return {
            "intent": intent,
            "confidence": 0.9,  # LLM-based gets high confidence
            "method": "llm"
        }
    
    def _classify_rule_based(self, text: str) -> Dict[str, any]:
        """Fallback rule-based classification"""
        scores = {intent: 0 for intent in Intent}
        
        # Score each intent based on keyword matches
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if pattern in text:
                    scores[intent] += 1
        
        # Get best intent
        if max(scores.values()) == 0:
            # No matches, check for greetings
            greetings = ["ciao", "salve", "buongiorno", "buonasera", "hey"]
            if any(greeting in text for greeting in greetings):
                return {
                    "intent": Intent.GENERAL_CONVERSATION,
                    "confidence": 0.8,
                    "method": "rule_based"
                }
            return {
                "intent": Intent.UNKNOWN,
                "confidence": 0.3,
                "method": "rule_based"
            }
        
        best_intent = max(scores, key=scores.get)
        confidence = min(scores[best_intent] * 0.3, 1.0)  # Scale confidence
        
        return {
            "intent": best_intent,
            "confidence": confidence,
            "method": "rule_based"
        }
    
    def is_confident(self, classification_result: Dict[str, any]) -> bool:
        """Check if classification confidence meets threshold"""
        return classification_result["confidence"] >= self.confidence_threshold
