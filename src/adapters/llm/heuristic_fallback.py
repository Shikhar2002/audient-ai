import logging
from typing import List
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import CallAnalysis, CallMetrics, MoodPoint

logger = logging.getLogger('callradar.llm.heuristic')

class HeuristicAnalyzer:
    """Rule-based analyzer when no LLM API keys are available."""
    
    def analyze(self, call_id: str, customer_name: str, agent_name: str,
                turns: List[Turn], metrics: CallMetrics) -> CallAnalysis:
        
        intent = "General Inquiry"
        issue_category = "other"
        resolved = False
        mood_timeline = []
        
        frustrated_keywords = ['frustrated', 'angry', 'terrible', 'worst', 'unacceptable', 'cancel', 'lawsuit']
        positive_keywords = ['thank you', 'thanks', 'great', 'awesome', 'appreciate', 'perfect', 'helpful']
        resolved_keywords = ['resolved', 'fixed', 'all set', 'working now']
        billing_keywords = ['bill', 'charge', 'invoice', 'fee']
        fraud_keywords = ['fraud', 'stolen', 'unauthorized']
        
        for turn in turns:
            text_lower = turn.text.lower()
            
            # Categories
            if any(k in text_lower for k in billing_keywords):
                issue_category = "billing_dispute"
                intent = "Billing Issue"
            elif any(k in text_lower for k in fraud_keywords):
                issue_category = "card_fraud_block"
                intent = "Fraud Report"
                
            # Resolution
            if any(k in text_lower for k in resolved_keywords):
                resolved = True
                
            # Mood
            mood_value = 0
            if any(k in text_lower for k in frustrated_keywords):
                mood_value = -1
            elif any(k in text_lower for k in positive_keywords):
                mood_value = 1
                
            if turn.speaker == 'agent' and mood_value == -1:
                mood_value = -1 # Agent frustrated
            elif turn.speaker == 'agent':
                mood_value = 0 # Default agent mood to neutral unless explicitly frustrated
                
            mood_timeline.append(MoodPoint(
                turn_index=turn.turn_index,
                speaker=turn.speaker,
                mood_value=mood_value,
                timestamp_ms=turn.start_ms,
                is_shift_point=False
            ))
            
        return CallAnalysis(
            call_id=call_id,
            intent=intent,
            issue_category=issue_category,
            resolved=resolved,
            summary="Analyzed via rule-based heuristic fallback.",
            mood_timeline=mood_timeline,
            mood_shift_turn_index=None,
            mood_shift_timestamp_ms=None,
            mood_shift_description=None,
            citations=[]
        )
