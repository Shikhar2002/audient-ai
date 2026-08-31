import os
import shutil
import subprocess
import logging
import wave
import struct
import math
from pathlib import Path
from typing import Tuple, Optional

logger = logging.getLogger('callradar.audio')

def find_ffmpeg_executable() -> Optional[str]:
    """Find FFmpeg executable across PATH, imageio-ffmpeg, and common Windows directories."""
    # 1. Check system PATH
    found = shutil.which('ffmpeg')
    if found:
        return found
    
    # 2. Check imageio_ffmpeg if installed
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass

    # 3. Check common Windows installation locations
    possible_paths = [
        r"C:\ProgramData\chocolatey\bin\ffmpeg.exe",
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\tools\ffmpeg\bin\ffmpeg.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\ffmpeg\bin\ffmpeg.exe"),
        os.path.expanduser(r"~\scoop\shims\ffmpeg.exe"),
        os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"),
    ]
    for p in possible_paths:
        if os.path.exists(p):
            return p

    return None

class FFmpegStereoSplitter:
    """Splits stereo telephone recordings: Left=Agent, Right=Customer.
    100% ground-truth diarization via native spatial channel separation."""
    
    def __init__(self, sample_rate: int = 8000, silence_threshold: float = -45.0):
        self.sample_rate = sample_rate
        self.silence_threshold = silence_threshold
        self.ffmpeg_exe = find_ffmpeg_executable()
    
    def demux(self, stereo_path: Path, call_id: str, cache_dir: Path) -> Tuple[Path, Path]:
        agent_out = cache_dir / f'{call_id}_agent.wav'
        customer_out = cache_dir / f'{call_id}_customer.wav'
        
        # If input is already a WAV file, we can split it in pure Python if FFmpeg is missing
        if not self.ffmpeg_exe and stereo_path.suffix.lower() == '.wav':
            logger.info(f"FFmpeg not found; splitting WAV in pure Python for call {call_id}")
            return self._split_wav_native(stereo_path, agent_out, customer_out)
        
        if not self.ffmpeg_exe:
            # If input is mp3/m4a, try installing or raising helpful message
            raise RuntimeError(
                "FFmpeg is required to process compressed audio (.mp3/.m4a). "
                "Please ensure FFmpeg is installed or run 'pip install imageio-ffmpeg' for automatic bundling."
            )
        
        # Run FFmpeg for Left channel (Agent)
        subprocess.run([
            self.ffmpeg_exe, '-y', '-i', str(stereo_path),
            '-af', 'pan=mono|c0=FL', '-ar', str(self.sample_rate), '-ac', '1',
            str(agent_out)
        ], check=True, capture_output=True)
        
        # Run FFmpeg for Right channel (Customer)
        subprocess.run([
            self.ffmpeg_exe, '-y', '-i', str(stereo_path),
            '-af', 'pan=mono|c0=FR', '-ar', str(self.sample_rate), '-ac', '1',
            str(customer_out)
        ], check=True, capture_output=True)
        
        self._validate_channel(agent_out, 'agent', call_id)
        self._validate_channel(customer_out, 'customer', call_id)
        
        return agent_out, customer_out

    def _split_wav_native(self, in_wav: Path, out_agent: Path, out_customer: Path) -> Tuple[Path, Path]:
        """Pure-Python stereo WAV demuxer with zero external dependencies."""
        with wave.open(str(in_wav), 'rb') as r:
            n_channels = r.getnchannels()
            sampwidth = r.getsampwidth()
            framerate = r.getframerate()
            n_frames = r.getnframes()
            frames = r.readframes(n_frames)
        
        if n_channels < 2:
            # Mono file fallback: duplicate channel
            with wave.open(str(out_agent), 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(sampwidth)
                w.setframerate(framerate)
                w.writeframes(frames)
            with wave.open(str(out_customer), 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(sampwidth)
                w.setframerate(framerate)
                w.writeframes(frames)
            return out_agent, out_customer

        # De-interleave stereo frames (Left=Agent, Right=Customer)
        # Assuming 16-bit PCM (<h)
        total_samples = n_frames * 2
        samples = struct.unpack(f'<{total_samples}h', frames)
        agent_samples = samples[0::2]
        customer_samples = samples[1::2]

        agent_frames = struct.pack(f'<{len(agent_samples)}h', *agent_samples)
        customer_frames = struct.pack(f'<{len(customer_samples)}h', *customer_samples)

        with wave.open(str(out_agent), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(sampwidth)
            w.setframerate(framerate)
            w.writeframes(agent_frames)

        with wave.open(str(out_customer), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(sampwidth)
            w.setframerate(framerate)
            w.writeframes(customer_frames)

        return out_agent, out_customer
    
    def _validate_channel(self, wav_path: Path, role: str, call_id: str):
        try:
            with wave.open(str(wav_path), 'rb') as wf:
                n_frames = wf.getnframes()
                if n_frames == 0:
                    return
                frames = wf.readframes(n_frames)
                samples = struct.unpack(f'<{len(frames)//2}h', frames)
                if not samples:
                    return
                rms = math.sqrt(sum(s**2 for s in samples) / len(samples))
                dbfs = 20 * math.log10(max(1.0, rms) / 32767.0)
                if dbfs < self.silence_threshold:
                    logger.warning(f'{role} channel is near-silent for call {call_id} (dBFS: {dbfs:.1f})')
        except Exception as e:
            logger.debug(f'Channel validation note for {role} in {call_id}: {e}')
