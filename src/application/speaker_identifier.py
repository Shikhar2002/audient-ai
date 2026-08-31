import re
from typing import List, Tuple, Optional
from src.domain.entities.turn import Turn

def extract_spoken_names(turns: List[Turn]) -> Tuple[Optional[str], Optional[str]]:
    """
    Auto-detects representative and customer names from spoken dialogue in early turns.
    e.g.:
    Agent: "Thank you for calling Acme Bank, my name is Rachel. How can I help you?"
    Customer: "Hi Rachel, this is David Miller calling about my credit card."
    """
    agent_name = None
    customer_name = None

    agent_patterns = [
        r"(?:my name is|this is|i'm|i am)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",
        r"speaking with\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)"
    ]
    customer_patterns = [
        r"(?:this is|my name is|i'm|i am|it's)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",
        r"(?:name is|i am)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)"
    ]

    stop_words = {'calling', 'support', 'help', 'today', 'speaking', 'bank', 'having', 'wondering', 'just', 'checking', 'wondering', 'wondering'}

    for t in turns[:4]:
        text = t.text
        if t.speaker == 'agent' and not agent_name:
            for p in agent_patterns:
                m = re.search(p, text, re.IGNORECASE)
                if m:
                    candidate = m.group(1).title()
                    if candidate.lower() not in stop_words and len(candidate) > 2:
                        agent_name = candidate
                        break
        elif t.speaker == 'customer' and not customer_name:
            for p in customer_patterns:
                m = re.search(p, text, re.IGNORECASE)
                if m:
                    candidate = m.group(1).title()
                    if candidate.lower() not in stop_words and len(candidate) > 2:
                        customer_name = candidate
                        break

    return agent_name, customer_name
