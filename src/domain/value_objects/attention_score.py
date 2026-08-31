from dataclasses import dataclass, field
from typing import Dict

@dataclass(frozen=True)
class AttentionScore:
    """Transparent, auditable 0-100 needs-attention score with component breakdown."""
    score: int
    breakdown: Dict[str, int] = field(default_factory=dict)
    primary_reason: str = ''
    
    def __post_init__(self):
        if not 0 <= self.score <= 100:
            object.__setattr__(self, 'score', max(0, min(100, self.score)))
