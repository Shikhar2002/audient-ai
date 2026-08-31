import logging
from typing import List
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import CallMetrics

logger = logging.getLogger('callradar.metrics')

class MetricsExtractor:
    def __init__(self, similarity_threshold: float = 0.82):
        self._threshold = similarity_threshold
        self._embedder = None
    
    def _get_embedder(self):
        if self._embedder is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._embedder = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                logger.debug(f'sentence-transformers not available: {e}')
                self._embedder = False
        return self._embedder
    
    def extract(self, turns: List[Turn], interruption_count: int = 0) -> CallMetrics:
        if not turns:
            return CallMetrics()
        
        agent_turns = [t for t in turns if t.speaker == 'agent']
        customer_turns = [t for t in turns if t.speaker == 'customer']
        
        agent_talk = sum(t.end_ms - t.start_ms for t in agent_turns)
        customer_talk = sum(t.end_ms - t.start_ms for t in customer_turns)
        ratio = agent_talk / max(customer_talk, 1)
        
        # Longest silence between consecutive turns
        sorted_turns = sorted(turns, key=lambda t: t.start_ms)
        max_silence = 0
        for i in range(1, len(sorted_turns)):
            gap = sorted_turns[i].start_ms - sorted_turns[i-1].end_ms
            if gap > max_silence:
                max_silence = gap
        
        total_dur = max(t.end_ms for t in turns)
        repeats = self._detect_repeats(agent_turns)
        
        return CallMetrics(
            talk_time_ratio=round(ratio, 2),
            longest_silence_ms=max(0, max_silence),
            interruption_count=interruption_count,
            repeat_question_count=repeats,
            total_duration_ms=total_dur,
            agent_talk_ms=agent_talk,
            customer_talk_ms=customer_talk
        )
    
    def _detect_repeats(self, agent_turns: List[Turn], threshold=None) -> int:
        if threshold is None:
            threshold = self._threshold
        if len(agent_turns) < 2:
            return 0
        
        texts = [t.text.strip() for t in agent_turns if len(t.text.strip()) > 10]
        if len(texts) < 2:
            return 0
        
        # 1. Try Sentence Transformers if installed
        try:
            embedder = self._get_embedder()
            if embedder:
                import numpy as np
                embeddings = embedder.encode(texts)
                repeats = 0
                for i in range(len(embeddings)):
                    for j in range(i+1, len(embeddings)):
                        sim = float(np.dot(embeddings[i], embeddings[j]) / (
                            np.linalg.norm(embeddings[i]) * np.linalg.norm(embeddings[j]) + 1e-8
                        ))
                        if sim > threshold:
                            repeats += 1
                return repeats
        except Exception:
            pass
        
        # 2. Resilient Fallback: RapidFuzz token_set_ratio or difflib
        repeats = 0
        try:
            from rapidfuzz import fuzz
            for i in range(len(texts)):
                for j in range(i+1, len(texts)):
                    ratio = fuzz.token_set_ratio(texts[i], texts[j]) / 100.0
                    if ratio >= 0.80:
                        repeats += 1
            return repeats
        except ImportError:
            import difflib
            for i in range(len(texts)):
                for j in range(i+1, len(texts)):
                    ratio = difflib.SequenceMatcher(None, texts[i].lower(), texts[j].lower()).ratio()
                    if ratio >= 0.75:
                        repeats += 1
            return repeats
