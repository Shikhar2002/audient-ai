from typing import Protocol, List
from ..entities.turn import Turn
from ..entities.analysis import CallAnalysis, CallMetrics

class LLMAnalyzer(Protocol):
    """Port for LLM-based call analysis. Implemented by adapters."""
    def analyze(
        self,
        call_id: str,
        customer_name: str, 
        agent_name: str,
        turns: List[Turn],
        metrics: CallMetrics
    ) -> CallAnalysis: ...
