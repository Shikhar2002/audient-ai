from typing import List
from src.domain.value_objects.burnout_signal import BurnoutSignal
from src.domain.ports.repository_port import CallRepository

def detect_agent_burnout(
    repo: CallRepository,
    agent_id: str,
    lookback: int = 10,
    high_risk_threshold: int = 60,
    consecutive_threshold: int = 3
) -> BurnoutSignal:
    """Analyze recent calls to detect agent burnout risk."""
    data = repo.get_agent_burnout(agent_id, lookback, high_risk_threshold)
    return BurnoutSignal(
        agent_id=data.get('agent_id', agent_id),
        agent_name=data.get('agent_name', 'Unknown'),
        consecutive_high_risk_count=data.get('consecutive_high_risk', 0),
        recent_attention_scores=data.get('recent_scores', []),
        agent_mood_trend=data.get('agent_mood_trend', 0.0)
    )

def get_wellness_board(
    repo: CallRepository,
    lookback: int = 10,
    high_risk_threshold: int = 60
) -> List[BurnoutSignal]:
    """Get burnout status for all agents."""
    all_data = repo.get_all_agents_burnout(lookback, high_risk_threshold)
    signals = []
    for data in all_data:
        signals.append(BurnoutSignal(
            agent_id=data.get('agent_id', ''),
            agent_name=data.get('agent_name', 'Unknown'),
            consecutive_high_risk_count=data.get('consecutive_high_risk', 0),
            recent_attention_scores=data.get('recent_scores', []),
            agent_mood_trend=data.get('agent_mood_trend', 0.0)
        ))
    return sorted(signals, key=lambda s: s.consecutive_high_risk_count, reverse=True)
