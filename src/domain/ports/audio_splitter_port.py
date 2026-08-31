from typing import Protocol, Tuple
from pathlib import Path

class AudioSplitter(Protocol):
    """Port for stereo audio channel splitting. Implemented by adapters."""
    def demux(self, stereo_path: Path, call_id: str, cache_dir: Path) -> Tuple[Path, Path]:
        """Split stereo file into agent (left) and customer (right) mono WAVs.
        Returns: (agent_wav_path, customer_wav_path)"""
        ...
