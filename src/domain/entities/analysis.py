from dataclasses import dataclass, field
from typing import List, Optional, Dict

@dataclass
class MoodPoint:
    turn_index: int
    speaker: str  # 'agent' | 'customer' — DUAL MOOD
    mood_value: int  # -2 to +2
    timestamp_ms: int
    is_shift_point: bool = False

@dataclass
class Citation:
    field: str  # 'intent'|'resolution'|'mood_shift'|'summary'
    turn_index: int
    quoted_text: str
    match_score: float = 0.0
    timestamp_ms: int = 0

@dataclass
class CallMetrics:
    talk_time_ratio: float = 0.0  # agent / customer
    longest_silence_ms: int = 0
    interruption_count: int = 0
    repeat_question_count: int = 0
    total_duration_ms: int = 0
    agent_talk_ms: int = 0
    customer_talk_ms: int = 0

@dataclass
class CallAnalysis:
    call_id: str
    intent: str = ''
    issue_category: str = 'other'  # billing_dispute|card_fraud_block|loan_query|account_access|complaint_escalation|other
    resolved: bool = False
    summary: str = ''
    attention_score: int = 0
    attention_breakdown: Dict[str, int] = field(default_factory=dict)
    primary_reason: str = ''
    mood_timeline: List[MoodPoint] = field(default_factory=list)
    mood_shift_turn_index: Optional[int] = None
    mood_shift_timestamp_ms: Optional[int] = None
    mood_shift_description: Optional[str] = None
    citations: List[Citation] = field(default_factory=list)
    metrics: Optional[CallMetrics] = None
