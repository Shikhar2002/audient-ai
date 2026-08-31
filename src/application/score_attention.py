from src.domain.entities.analysis import CallAnalysis, CallMetrics, MoodPoint
from src.domain.value_objects.attention_score import AttentionScore
from typing import Dict, List

def calculate_attention_score(
    metrics: CallMetrics,
    analysis: CallAnalysis,
    weights: Dict[str, int] = None
) -> AttentionScore:
    """Transparent 0-100 rubric with auditable breakdown. No LLM involved."""
    if weights is None:
        weights = {
            'unresolved': 35,
            'negative_mood_shift': 25,
            'agent_mood_decline': 10,
            'empathy_gap': 10,
            'repeat_question': 15,
            'long_silence_gap': 15,
            'abnormal_handle_time': 10,
        }
    
    breakdown = {}
    
    # 1. Unresolved issue
    breakdown['unresolved_issue'] = weights.get('unresolved', 35) if not analysis.resolved else 0
    
    # 2. Negative customer mood shift
    customer_moods = [m for m in analysis.mood_timeline if m.speaker == 'customer']
    has_negative_shift = analysis.mood_shift_turn_index is not None and any(
        m.mood_value < 0 for m in customer_moods if m.turn_index == analysis.mood_shift_turn_index
    )
    breakdown['negative_mood_shift'] = weights.get('negative_mood_shift', 25) if has_negative_shift else 0
    
    # 3. Agent mood decline (NEW)
    agent_moods = [m for m in analysis.mood_timeline if m.speaker == 'agent']
    agent_declining = False
    if len(agent_moods) >= 3:
        first_half = agent_moods[:len(agent_moods)//2]
        second_half = agent_moods[len(agent_moods)//2:]
        avg_first = sum(m.mood_value for m in first_half) / len(first_half)
        avg_second = sum(m.mood_value for m in second_half) / len(second_half)
        if avg_second < avg_first - 0.5:
            agent_declining = True
    breakdown['agent_mood_decline'] = weights.get('agent_mood_decline', 10) if agent_declining else 0
    
    # 4. Empathy gap (NEW): customer distressed but agent neutral/positive
    empathy_gap = False
    for cm in customer_moods:
        if cm.mood_value <= -1:
            matching_agent = next((am for am in agent_moods if am.turn_index == cm.turn_index + 1), None)
            if matching_agent and matching_agent.mood_value >= 0:
                empathy_gap = True
                break
    breakdown['empathy_gap'] = weights.get('empathy_gap', 10) if empathy_gap else 0
    
    # 5. Repeat questions
    breakdown['repeat_questions'] = min(
        weights.get('repeat_question', 15),
        metrics.repeat_question_count * 5
    )
    
    # 6. Long silence gap (>90s)
    breakdown['long_silence_gap'] = weights.get('long_silence_gap', 15) if metrics.longest_silence_ms > 90000 else 0
    
    # 7. Abnormal handle time
    abnormal = metrics.total_duration_ms > 600000 or metrics.total_duration_ms < 45000
    breakdown['abnormal_handle_time'] = weights.get('abnormal_handle_time', 10) if abnormal else 0
    
    # Interruption penalty (additive, capped)
    interruption_penalty = min(metrics.interruption_count * 3, 10)
    
    total = sum(breakdown.values()) + interruption_penalty
    total = max(0, min(100, total))
    
    # Determine primary reason
    primary = max(breakdown, key=breakdown.get) if breakdown else 'none'
    reason_labels = {
        'unresolved_issue': 'Issue left unresolved',
        'negative_mood_shift': 'Customer mood deteriorated',
        'agent_mood_decline': 'Agent showed signs of stress',
        'empathy_gap': 'Agent missed empathy cue',
        'repeat_questions': 'Agent repeated questions',
        'long_silence_gap': 'Extended silence gap',
        'abnormal_handle_time': 'Unusual call duration',
    }
    
    return AttentionScore(
        score=int(total),
        breakdown=breakdown,
        primary_reason=reason_labels.get(primary, 'Escalation review')
    )
