import logging
from typing import List, Dict, Any, Optional
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import CallAnalysis, CallMetrics
from src.adapters.llm.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from src.adapters.llm.openrouter_client import OpenRouterCouncil

logger = logging.getLogger('callradar.council')

class CouncilDeliberator:
    """Multi-model deliberation engine for high-uncertainty or high-attention calls.
    Queries multiple frontier models in parallel and synthesizes a consensus verdict."""

    def __init__(self, openrouter_council: Optional[OpenRouterCouncil] = None):
        self.council = openrouter_council or OpenRouterCouncil()

    async def deliberate_call(
        self,
        call_id: str,
        customer_name: str,
        agent_name: str,
        turns: List[Turn],
        metrics: CallMetrics
    ) -> Dict[str, Any]:
        """Execute multi-model deliberation for a single call."""
        transcript_lines = [f"[{t.turn_index}] {t.speaker.upper()} ({t.start_ms}ms): {t.text}" for t in turns]
        user_prompt = USER_PROMPT_TEMPLATE.format(
            call_id=call_id,
            customer_name=customer_name,
            agent_name=agent_name,
            turn_count=len(turns),
            duration_seconds=metrics.total_duration_ms // 1000,
            talk_ratio=metrics.talk_time_ratio,
            longest_silence_ms=metrics.longest_silence_ms,
            interruption_count=metrics.interruption_count,
            repeat_question_count=metrics.repeat_question_count,
            transcript_text="\n".join(transcript_lines)
        )

        logger.info(f"Initiating multi-model council deliberation for call {call_id}...")
        try:
            consensus_result = await self.council.deliberate(SYSTEM_PROMPT, user_prompt)
            return {
                "status": "success",
                "call_id": call_id,
                "consensus": consensus_result,
                "model_count": 3
            }
        except Exception as e:
            logger.error(f"Council deliberation failed: {e}", exc_info=True)
            return {
                "status": "error",
                "call_id": call_id,
                "error": str(e)
            }
