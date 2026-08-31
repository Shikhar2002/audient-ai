from pathlib import Path
from typing import List, Tuple
from pydub import AudioSegment
from pydub.silence import detect_nonsilent

class VADProcessor:
    """Voice Activity Detection for silence trimming."""
    
    def __init__(self, min_silence_ms: int = 400, silence_thresh_dbfs: int = -40):
        self.min_silence_ms = min_silence_ms
        self.silence_thresh = silence_thresh_dbfs
    
    def get_voice_segments(self, wav_path: Path) -> List[Tuple[int, int]]:
        """Returns list of (start_ms, end_ms) voice segments."""
        audio = AudioSegment.from_wav(str(wav_path))
        ranges = detect_nonsilent(
            audio,
            min_silence_len=self.min_silence_ms,
            silence_thresh=self.silence_thresh
        )
        return ranges or []
