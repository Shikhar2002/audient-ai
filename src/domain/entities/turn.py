from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class WordTimestamp:
    word: str
    start_s: float
    end_s: float
    confidence: float = 1.0

@dataclass 
class TranscriptSegment:
    start: float  # seconds
    end: float
    text: str
    speaker: str = ''
    words: List[WordTimestamp] = field(default_factory=list)

@dataclass
class Turn:
    turn_index: int
    speaker: str  # 'agent' | 'customer'
    start_ms: int
    end_ms: int
    text: str
    words: List[WordTimestamp] = field(default_factory=list)
