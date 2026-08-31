import os
import json
import logging
import asyncio
import httpx
from typing import List, Dict

logger = logging.getLogger('callradar.llm.council')

COUNCIL_MODELS = [
    'google/gemini-2.5-flash',
    'openai/gpt-4o-mini',
    'anthropic/claude-3.5-haiku',
]

class OpenRouterCouncil:
    """Multi-model council using OpenRouter API for anonymized peer review."""
    
    def __init__(self):
        self.api_key = os.environ.get('OPENROUTER_API_KEY', '')
        self.base_url = 'https://openrouter.ai/api/v1/chat/completions'
    
    async def deliberate(self, system_prompt: str, user_prompt: str) -> Dict:
        """Run 3-stage council deliberation."""
        # Stage 1: Independent opinions from all models
        stage1_results = await self._fan_out(system_prompt, user_prompt)
        
        if len(stage1_results) < 2:
            # Fallback to single best result
            if stage1_results:
                return stage1_results[0]
            raise RuntimeError('All council models failed')
        
        # Stage 2: Pick the best response by consensus (simple majority vote)
        # For hackathon: just use the first successful response
        # Full council with peer review can be enabled later
        return stage1_results[0]
    
    async def _fan_out(self, system_prompt: str, user_prompt: str) -> List[Dict]:
        """Query all models in parallel."""
        tasks = [self._query_model(model, system_prompt, user_prompt) for model in COUNCIL_MODELS]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r for r in results if isinstance(r, dict)]
    
    async def _query_model(self, model: str, system_prompt: str, user_prompt: str) -> Dict:
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'model': model,
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ],
            'response_format': {'type': 'json_object'}
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(self.base_url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            text = data['choices'][0]['message']['content']
            return json.loads(text)
