from typing import Protocol, List
from pathlib import Path
from ..entities.turn import TranscriptSegment

class STTEngine(Protocol):
    """Port for Speech-to-Text engines. Implemented by adapters."""
    def transcribe(self, audio_path: Path) -> List[TranscriptSegment]: ...
