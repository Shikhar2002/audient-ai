from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# ── Customer DTOs ─────────────────────────────────────────────────────────────

class CustomerSummaryOut(BaseModel):
    id: str
    name: str
    call_count: int
    latest_call_date: Optional[str] = None
    avg_attention_score: Optional[float] = None
    risk_level: str

class CustomerCallItemOut(BaseModel):
    call_id: str
    agent_name: str
    start_time: Optional[str] = None
    duration_ms: int
    attention_score: Optional[int] = None
    issue_category: Optional[str] = None
    resolved: Optional[bool] = None
    summary: Optional[str] = None
    audio_url: str

class CustomerDetailOut(BaseModel):
    id: str
    name: str
    total_calls: int
    calls: List[CustomerCallItemOut]

# ── Per-Call DTOs (The Money View) ──────────────────────────────────────────

class TurnOut(BaseModel):
    turn_index: int
    speaker: str
    start_ms: int
    end_ms: int
    text: str

class MoodPointOut(BaseModel):
    turn_index: int
    speaker: str
    mood_value: int
    timestamp_ms: int
    is_shift_point: bool = False

class CitationOut(BaseModel):
    analysis_field: str
    turn_index: int
    quoted_text: str
    match_score: float
    timestamp_ms: int

class CallMetricsOut(BaseModel):
    talk_time_ratio: float
    longest_silence_ms: int
    interruption_count: int
    repeat_question_count: int
    total_duration_ms: int
    agent_talk_ms: int
    customer_talk_ms: int

class AnalysisOut(BaseModel):
    intent: str
    issue_category: str
    resolved: bool
    summary: str
    attention_score: int
    attention_breakdown: Dict[str, int] = Field(default_factory=dict)
    primary_reason: str
    mood_shift_turn_index: Optional[int] = None
    mood_shift_timestamp_ms: Optional[int] = None
    mood_shift_description: Optional[str] = None
    citations: List[CitationOut] = Field(default_factory=list)

class CallDetailOut(BaseModel):
    call_id: str
    customer_id: str
    customer_name: str
    agent_id: str
    agent_name: str
    audio_url: str
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    duration_ms: int
    pipeline_status: str
    turns: List[TurnOut] = Field(default_factory=list)
    mood_timeline: List[MoodPointOut] = Field(default_factory=list)
    analysis: Optional[AnalysisOut] = None
    metrics: Optional[CallMetricsOut] = None

# ── Across-All-Calls DTOs ───────────────────────────────────────────────────

class AttentionQueueItem(BaseModel):
    call_id: str
    customer_id: str
    customer_name: str
    agent_name: str
    attention_score: int
    primary_reason: str
    issue_category: str
    resolved: bool
    summary: str
    duration_ms: int
    start_time: Optional[str] = None
    mood_shift_timestamp_ms: Optional[int] = None
    audio_url: str

class TrendingIssueItem(BaseModel):
    issue_category: str
    count_current_period: int
    count_previous_period: int
    delta_percent: float
    resolved_count: int
    avg_attention_score: float

class AgentStatsOut(BaseModel):
    agent_id: str
    agent_name: str
    total_calls: int
    avg_handle_time_ms: int
    resolution_rate: float
    avg_attention_score: float
    repeat_question_rate: float

class AgentBurnoutOut(BaseModel):
    agent_id: str
    agent_name: str
    consecutive_high_risk: int
    recent_scores: List[int]
    agent_mood_trend: float
    risk_level: str

# ── Feedback & Sandbox DTOs ─────────────────────────────────────────────────

class FeedbackIn(BaseModel):
    call_id: str
    field: str
    old_value: str = ""
    new_value: str = ""
    corrected_by: str = "manager"

class IngestResponse(BaseModel):
    call_id: str
    status: str
    message: str
    check_url: str
    customer_name: str
    agent_name: str
