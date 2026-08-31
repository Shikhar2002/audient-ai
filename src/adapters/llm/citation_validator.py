import logging
import difflib
from typing import List, Optional, Tuple

try:
    from rapidfuzz import fuzz
    HAS_RAPIDFUZZ = True
except ImportError:
    HAS_RAPIDFUZZ = False

from src.domain.entities.turn import Turn
from src.domain.entities.analysis import Citation

logger = logging.getLogger('callradar.citation')

def calculate_similarity(s1: str, s2: str) -> float:
    """Calculate substring similarity ratio."""
    s1_clean = s1.strip().lower()
    s2_clean = s2.strip().lower()
    if not s1_clean or not s2_clean:
        return 0.0
    if s1_clean in s2_clean:
        return 1.0
    if HAS_RAPIDFUZZ:
        return fuzz.partial_ratio(s1_clean, s2_clean) / 100.0
    
    # Fallback to difflib
    matcher = difflib.SequenceMatcher(None, s1_clean, s2_clean)
    # Find longest match
    match = matcher.find_longest_match(0, len(s1_clean), 0, len(s2_clean))
    if match.size > 0:
        return match.size / len(s1_clean)
    return matcher.ratio()

class CitationValidator:
    """Validates LLM citation claims against actual transcript text.
    Prevents hallucinated citations that would score NEGATIVE on judge day."""
    
    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold
    
    def validate_all(self, citations: List[Citation], turns: List[Turn]) -> List[Citation]:
        """Validate all citations. Returns only verified ones."""
        validated = []
        for cit in citations:
            result = self.validate_one(cit, turns)
            if result:
                validated.append(result)
            else:
                logger.warning(f'Dropped unverified citation: field={cit.field}, turn={cit.turn_index}')
        return validated
    
    def validate_one(self, citation: Citation, turns: List[Turn]) -> Optional[Citation]:
        """Validate a single citation. Returns corrected citation or None."""
        # Try claimed turn first
        if 0 <= citation.turn_index < len(turns):
            actual_text = turns[citation.turn_index].text
            score = calculate_similarity(citation.quoted_text, actual_text)
            
            if score >= self.threshold:
                return Citation(
                    field=citation.field,
                    turn_index=citation.turn_index,
                    quoted_text=citation.quoted_text,
                    match_score=score,
                    timestamp_ms=turns[citation.turn_index].start_ms
                )
        
        # Fallback: search all turns for best match
        best_turn, best_score = self._find_best_match(citation.quoted_text, turns)
        if best_score >= self.threshold:
            logger.info(f'Citation recovered: field={citation.field}, claimed_turn={citation.turn_index} -> actual_turn={best_turn}')
            return Citation(
                field=citation.field,
                turn_index=best_turn,
                quoted_text=citation.quoted_text,
                match_score=best_score,
                timestamp_ms=turns[best_turn].start_ms
            )
        
        return None  # Drop unverifiable citation
    
    def _find_best_match(self, quoted_text: str, turns: List[Turn]) -> Tuple[int, float]:
        best_turn = 0
        best_score = 0.0
        for i, turn in enumerate(turns):
            score = calculate_similarity(quoted_text, turn.text)
            if score > best_score:
                best_score = score
                best_turn = i
        return best_turn, best_score
