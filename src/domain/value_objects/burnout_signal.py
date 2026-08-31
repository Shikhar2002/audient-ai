from dataclasses import dataclass
from typing import List

@dataclass
class BurnoutSignal:
    """Tracks consecutive high-risk calls per agent for burnout detection."""
    agent_id: str
    agent_name: str
    consecutive_high_risk_count: int = 0
    recent_attention_scores: List[int] = None  # last N calls
    agent_mood_trend: float = 0.0  # average agent mood across recent calls
    risk_level: str = 'normal'  # normal|watch|critical
    
    def __post_init__(self):
        if self.recent_attention_scores is None:
            self.recent_attention_scores = []
        if self.consecutive_high_risk_count >= 5:
            self.risk_level = 'critical'
        elif self.consecutive_high_risk_count >= 3:
            self.risk_level = 'watch'
