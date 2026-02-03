from typing import TypedDict, Annotated, Sequence, Dict, Any, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import logging
import os

from ..nlp.intent_classifier import IntentClassifier, Intent
from ..nlp.entity_extractor import EntityExtractor
from ..tools.query_tool import FinancialTools

logger = logging.getLogger(__name__)


class ConversationState(TypedDict):
    """State for the conversation graph"""
    messages: Sequence[BaseMessage]
    user_input: str
    intent: Optional[str]
    intent_confidence: Optional[float]
    entities: Optional[Dict[str, Any]]
    query_results: Optional[Dict[str, Any]]
    response: Optional[str]
    should_continue: bool


class FinancialAssistantGraph:
    """LangGraph-based financial assistant"""
    
    def __init__(self, database_session, llm_provider: str = "openai"):
        """
        Initialize the financial assistant graph
        
        Args:
            database_session: SQLAlchemy database session
            llm_provider: LLM provider ('openai' or 'ollama')
        """
        self.session = database_session
        self.llm_provider = llm_provider
        
        # Initialize components
        self.intent_classifier = IntentClassifier(llm_provider=llm_provider)
        self.entity_extractor = EntityExtractor()
        self.financial_tools = FinancialTools(database_session)
        
        # Initialize LLM
        self.llm = self._init_llm()
        
        # Build graph
        self.graph = self._build_graph()
    
    def _init_llm(self):
        """Initialize LLM based on provider"""
        if self.llm_provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not found in environment variables")
            model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            return ChatGoogleGenerativeAI(
                model=model,
                temperature=0.7,
                google_api_key=api_key,
                convert_system_message_to_human=True  # Gemini compatibility
            )
        elif self.llm_provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            model = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
            return ChatOpenAI(temperature=0.7, model=model, api_key=api_key)
        else:
            # For now, default to Gemini. Ollama integration can be added later
            logger.warning("Ollama provider not yet implemented, using Gemini")
            from langchain_google_genai import ChatGoogleGenerativeAI
            api_key = os.getenv("GOOGLE_API_KEY")
            return ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                temperature=0.7,
                google_api_key=api_key,
                convert_system_message_to_human=True
            )
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine"""
        workflow = StateGraph(ConversationState)
        
        # Add nodes
        workflow.add_node("classify_intent", self._classify_intent_node)
        workflow.add_node("extract_entities", self._extract_entities_node)
        workflow.add_node("query_data", self._query_data_node)
        workflow.add_node("generate_response", self._generate_response_node)
        
        # Define edges
        workflow.set_entry_point("classify_intent")
        workflow.add_edge("classify_intent", "extract_entities")
        workflow.add_conditional_edges(
            "extract_entities",
            self._should_query_data,
            {
                "query": "query_data",
                "respond": "generate_response"
            }
        )
        workflow.add_edge("query_data", "generate_response")
        workflow.add_edge("generate_response", END)
        
        return workflow.compile()
    
    def _classify_intent_node(self, state: ConversationState) -> ConversationState:
        """Node: Classify user intent"""
        user_input = state["user_input"]
        
        logger.info(f"Classifying intent for: {user_input}")
        
        # Use LLM-based classification if available
        try:
            classification = self.intent_classifier.classify(user_input, use_llm=True)
        except Exception as e:
            logger.warning(f"LLM classification failed: {e}, using rule-based")
            classification = self.intent_classifier.classify(user_input, use_llm=False)
        
        state["intent"] = classification["intent"].value
        state["intent_confidence"] = classification["confidence"]
        
        logger.info(f"Classified intent: {state['intent']} (confidence: {state['intent_confidence']:.2f})")
        
        return state
    
    def _extract_entities_node(self, state: ConversationState) -> ConversationState:
        """Node: Extract entities from user input"""
        user_input = state["user_input"]
        intent = state["intent"]
        
        logger.info("Extracting entities")
        
        entities = self.entity_extractor.extract(user_input, intent)
        validated_entities = self.entity_extractor.validate_entities(entities, intent)
        
        state["entities"] = validated_entities
        
        logger.info(f"Extracted entities: {validated_entities}")
        
        return state
    
    def _should_query_data(self, state: ConversationState) -> str:
        """Conditional edge: Determine if we need to query data"""
        intent = state["intent"]
        
        # These intents require data queries
        query_intents = [
            Intent.QUERY_BALANCE.value,
            Intent.QUERY_EXPENSES.value,
            Intent.QUERY_CATEGORY.value,
            Intent.QUERY_BUDGET.value
        ]
        
        if intent in query_intents:
            return "query"
        else:
            return "respond"
    
    def _query_data_node(self, state: ConversationState) -> ConversationState:
        """Node: Query financial data"""
        intent = state["intent"]
        entities = state.get("entities", {})
        
        logger.info(f"Querying data for intent: {intent}")
        
        try:
            if intent == Intent.QUERY_EXPENSES.value:
                start_date = entities.get("start_date")
                end_date = entities.get("end_date")
                category = entities.get("category")
                
                if start_date and end_date:
                    total = float(self.financial_tools.analytics_repo.get_total_expenses(start_date, end_date))
                    by_category = self.financial_tools.analytics_repo.get_expenses_by_category(start_date, end_date)
                    
                    state["query_results"] = {
                        "total": total,
                        "by_category": {cat: float(amt) for cat, amt in by_category.items()},
                        "start_date": str(start_date),
                        "end_date": str(end_date)
                    }
            
            elif intent == Intent.QUERY_CATEGORY.value:
                category = entities.get("category")
                start_date = entities.get("start_date")
                end_date = entities.get("end_date")
                
                if category and start_date and end_date:
                    transactions = self.financial_tools.transaction_repo.get_by_category(category, start_date, end_date)
                    total = sum(float(t.amount) for t in transactions)
                    
                    state["query_results"] = {
                        "category": category,
                        "total": total,
                        "count": len(transactions)
                    }
            
            elif intent == Intent.QUERY_BALANCE.value:
                start_date = entities.get("start_date")
                end_date = entities.get("end_date")
                
                balance = float(self.financial_tools.analytics_repo.get_balance(start_date, end_date))
                income = float(self.financial_tools.analytics_repo.get_total_income(start_date, end_date) if start_date and end_date else 0)
                expenses = float(self.financial_tools.analytics_repo.get_total_expenses(start_date, end_date) if start_date and end_date else 0)
                
                state["query_results"] = {
                    "balance": balance,
                    "income": income,
                    "expenses": expenses
                }
            
            elif intent == Intent.QUERY_BUDGET.value:
                category = entities.get("category")
                if category:
                    budget_status = self.financial_tools.budget_repo.get_budget_status(category)
                    state["query_results"] = budget_status
        
        except Exception as e:
            logger.error(f"Error querying data: {e}")
            state["query_results"] = {"error": str(e)}
        
        logger.info(f"Query results: {state['query_results']}")
        
        return state
    
    def _generate_response_node(self, state: ConversationState) -> ConversationState:
        """Node: Generate natural language response"""
        intent = state["intent"]
        entities = state.get("entities", {})
        query_results = state.get("query_results", {})
        
        logger.info("Generating response")
        
        # Build context for LLM
        system_prompt = """Sei un assistente finanziario virtuale amichevole e competente.
Il tuo compito è fornire risposte chiare e utili sulle finanze personali dell'utente.
Usa un tono professionale ma cordiale. Rispondi sempre in italiano.
Usa gli euro (€) per formattare gli importi con 2 decimali.
Se i dati mostrano problemi (es. budget superato), fornisci suggerimenti costruttivi."""
        
        # Create context from query results
        context_parts = []
        
        if query_results:
            if "error" in query_results:
                context_parts.append(f"Errore nel recupero dati: {query_results['error']}")
            else:
                if intent == Intent.QUERY_EXPENSES.value:
                    total = query_results.get("total", 0)
                    by_category = query_results.get("by_category", {})
                    time_period = entities.get("time_period", "nel periodo specificato")
                    
                    context_parts.append(f"Spese totali {time_period}: €{total:.2f}")
                    if by_category:
                        top_categories = sorted(by_category.items(), key=lambda x: x[1], reverse=True)[:3]
                        context_parts.append("Principali categorie: " + ", ".join([f"{cat} (€{amt:.2f})" for cat, amt in top_categories]))
                
                elif intent == Intent.QUERY_CATEGORY.value:
                    category = query_results.get("category")
                    total = query_results.get("total", 0)
                    count = query_results.get("count", 0)
                    context_parts.append(f"Spese in {category}: €{total:.2f} ({count} transazioni)")
                
                elif intent == Intent.QUERY_BALANCE.value:
                    balance = query_results.get("balance", 0)
                    income = query_results.get("income", 0)
                    expenses = query_results.get("expenses", 0)
                    context_parts.append(f"Bilancio: €{balance:.2f} (Entrate: €{income:.2f}, Uscite: €{expenses:.2f})")
                
                elif intent == Intent.QUERY_BUDGET.value:
                    category = query_results.get("category")
                    limit = query_results.get("limit", 0)
                    spent = query_results.get("spent", 0)
                    remaining = query_results.get("remaining", 0)
                    percentage = query_results.get("percentage", 0)
                    is_over = query_results.get("is_over_budget", False)
                    
                    context_parts.append(f"Budget {category}: €{spent:.2f} / €{limit:.2f} spesi ({percentage:.1f}%)")
                    if is_over:
                        context_parts.append(f"⚠️ Budget superato di €{abs(remaining):.2f}")
                    else:
                        context_parts.append(f"Rimanente: €{remaining:.2f}")
        
        context = "\n".join(context_parts) if context_parts else "Nessun dato disponibile."
        
        user_message = state["user_input"]
        
        # Generate response using LLM
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("system", f"Dati finanziari:\n{context}"),
                ("user", "{input}")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({"input": user_message})
            
            state["response"] = response.content
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            # Fallback to template-based response
            state["response"] = f"Ho recuperato i seguenti dati:\n{context}"
        
        logger.info(f"Generated response: {state['response'][:100]}...")
        
        return state
    
    def chat(self, user_input: str) -> str:
        """
        Process user input and generate response
        
        Args:
            user_input: User's message
            
        Returns:
            Assistant's response
        """
        # Initialize state
        initial_state = ConversationState(
            messages=[HumanMessage(content=user_input)],
            user_input=user_input,
            intent=None,
            intent_confidence=None,
            entities=None,
            query_results=None,
            response=None,
            should_continue=True
        )
        
        # Run graph
        final_state = self.graph.invoke(initial_state)
        
        return final_state["response"]
