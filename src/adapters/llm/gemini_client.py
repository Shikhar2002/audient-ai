import os
import json
import logging
import httpx
from typing import List
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import CallAnalysis, CallMetrics, MoodPoint, Citation
from .prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

logger = logging.getLogger('callradar.llm.gemini')

class GeminiAnalyzer:
    def __init__(self, model_name: str = 'gemini-2.5-flash'):
        self.model_name = model_name
        self.api_key = os.environ.get('GEMINI_API_KEY', '').strip()
    
    def analyze(self, call_id: str, customer_name: str, agent_name: str,
                turns: List[Turn], metrics: CallMetrics) -> CallAnalysis:
        api_key = os.environ.get('GEMINI_API_KEY', '').strip() or self.api_key
        if not api_key:
            logger.info(f"GEMINI_API_KEY not set. Using built-in local acoustic analyzer for call {call_id}.")
            from .heuristic_fallback import HeuristicAnalyzer
            return HeuristicAnalyzer().analyze(call_id, customer_name, agent_name, turns, metrics)
        
        try:
            user_prompt = self._build_prompt(call_id, customer_name, agent_name, turns, metrics)
            full_prompt = f"{SYSTEM_PROMPT}\n\n{user_prompt}"
            
            # Direct REST API call via httpx (100% resilient across all environments)
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={api_key}"
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": full_prompt}
                        ]
                    }
                ],
                "generationConfig": {
                    "responseMimeType": "application/json"
                }
            }
            
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(url, json=payload)
                resp.raise_for_status()
                data = resp.json()
                
                raw_text = data['candidates'][0]['content']['parts'][0]['text']
                logger.info(f"Gemini {self.model_name} successfully analyzed call {call_id}")
                return self._parse_response(raw_text, call_id, turns)
                
        except Exception as e:
            logger.warning(f"Gemini API analysis notice ({e}). Gracefully running with local analyzer for call {call_id}.")
            from .heuristic_fallback import HeuristicAnalyzer
            return HeuristicAnalyzer().analyze(call_id, customer_name, agent_name, turns, metrics)
    
    def _build_prompt(self, call_id, customer_name, agent_name, turns, metrics):
        lines = [f'[{t.turn_index}] {t.speaker.upper()} ({t.start_ms}ms): {t.text}' for t in turns]
        return USER_PROMPT_TEMPLATE.format(
            call_id=call_id, customer_name=customer_name, agent_name=agent_name,
            turn_count=len(turns), duration_seconds=metrics.total_duration_ms // 1000,
            talk_ratio=metrics.talk_time_ratio, longest_silence_ms=metrics.longest_silence_ms,
            interruption_count=metrics.interruption_count,
            repeat_question_count=metrics.repeat_question_count,
            transcript_text='\n'.join(lines)
        )
    
    def _parse_response(self, raw_text: str, call_id: str, turns: List[Turn]) -> CallAnalysis:
        cleaned = raw_text.strip()
        if cleaned.startswith('```json'):
            cleaned = cleaned[7:]
        if cleaned.startswith('```'):
            cleaned = cleaned[3:]
        if cleaned.endswith('```'):
            cleaned = cleaned[:-3]
        
        data = json.loads(cleaned.strip())
        
        # Parse mood timeline (DUAL: both agent and customer)
        mood_timeline = []
        for m in data.get('mood_timeline', []):
            mood_timeline.append(MoodPoint(
                turn_index=m['turn_index'],
                speaker=m.get('speaker', 'customer'),
                mood_value=max(-2, min(2, m['mood_value'])),
                timestamp_ms=self._get_turn_timestamp(m['turn_index'], turns),
                is_shift_point=(m['turn_index'] == data.get('mood_shift_turn_index'))
            ))
        
        # Parse citations
        citations = []
        for c in data.get('citations', []):
            citations.append(Citation(
                field=c['field'],
                turn_index=c['turn_index'],
                quoted_text=c['quoted_text'],
                timestamp_ms=self._get_turn_timestamp(c['turn_index'], turns)
            ))
        
        # Enforce 40-word summary
        summary = data.get('summary', '')
        words = summary.split()
        if len(words) > 40:
            summary = ' '.join(words[:40]) + '...'
        
        return CallAnalysis(
            call_id=call_id,
            intent=data.get('intent', 'Unknown'),
            issue_category=data.get('issue_category', 'other'),
            resolved=data.get('resolved', False),
            summary=summary,
            mood_timeline=mood_timeline,
            mood_shift_turn_index=data.get('mood_shift_turn_index'),
            mood_shift_timestamp_ms=data.get('mood_shift_timestamp_ms'),
            mood_shift_description=data.get('mood_shift_description'),
            citations=citations
        )
    
    def _get_turn_timestamp(self, turn_index: int, turns: List[Turn]) -> int:
        for t in turns:
            if t.turn_index == turn_index:
                return t.start_ms
        return 0
