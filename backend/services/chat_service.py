from typing import Dict, Any

def detect_intent(question: str) -> str:
    """Placeholder method to detect intent from query."""
    return "unknown"

def extract_entities(question: str) -> Dict[str, Any]:
    """Placeholder method to extract named entities from query."""
    return {}

def process_question(question: str) -> Dict[str, Any]:
    """Placeholder method to process chat query and return mock response."""
    intent = detect_intent(question)
    entities = extract_entities(question)
    return {
        "question": question,
        "intent": intent,
        "entities": entities
    }
