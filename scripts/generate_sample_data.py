import os
import json
import math
import struct
import wave
from pathlib import Path
from datetime import datetime, timedelta

def create_synthetic_stereo_wav(filepath: Path, duration_seconds: int = 15, agent_freq: int = 440, customer_freq: int = 300):
    """Generate an 8kHz stereo WAV file with distinct Left (Agent) and Right (Customer) synthetic audio."""
    sample_rate = 8000
    num_samples = duration_seconds * sample_rate
    
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(filepath), 'wb') as wav_file:
        wav_file.setnchannels(2)  # Stereo
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        
        frames = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            # Agent speaks in intervals [0-5s, 8-12s]
            if (0 <= t < 5) or (8 <= t < 12):
                agent_val = int(math.sin(2 * math.pi * agent_freq * t) * 16000)
            else:
                agent_val = 0
                
            # Customer speaks in intervals [4-9s, 11-15s] (interruption around 4-5s, 8-9s)
            if (4 <= t < 9) or (11 <= t < 15):
                customer_val = int(math.sin(2 * math.pi * customer_freq * t) * 16000)
            else:
                customer_val = 0
                
            frames.extend(struct.pack('<hh', agent_val, customer_val))
            
        wav_file.writeframes(frames)

def generate_sample_dataset(data_dir: Path = Path("callradar-data"), num_calls: int = 10):
    audio_dir = data_dir / "audio"
    metadata_dir = data_dir / "metadata"
    audio_dir.mkdir(parents=True, exist_ok=True)
    metadata_dir.mkdir(parents=True, exist_ok=True)
    
    customers = ["Alice Walker", "David Miller", "Elena Rostova", "Marcus Vance", "Sarah Jenkins"]
    agents = ["James Wilson", "Rachel Torres", "Michael Scott", "Karen Filippelli"]
    categories = ["billing_dispute", "card_fraud_block", "loan_query", "account_access", "complaint_escalation"]
    
    base_time = datetime.utcnow() - timedelta(days=3)
    
    for i in range(1, num_calls + 1):
        call_id = f"call_{i:04d}"
        wav_path = audio_dir / f"{call_id}.mp3"  # .mp3 suffix or .wav
        create_synthetic_stereo_wav(wav_path, duration_seconds=12 + (i % 8))
        
        cust = customers[i % len(customers)]
        agt = agents[i % len(agents)]
        call_time = base_time + timedelta(hours=i * 4)
        
        meta = {
            "id": call_id,
            "customer_name": cust,
            "customer_id": cust.lower().replace(" ", "_"),
            "agent_name": agt,
            "agent_id": agt.lower().replace(" ", "_"),
            "start_time": call_time.isoformat(),
            "intended_category": categories[i % len(categories)]
        }
        
        with open(metadata_dir / f"{call_id}.json", "w") as f:
            json.dump(meta, f, indent=2)
            
    print(f"Generated {num_calls} sample calls in {data_dir.resolve()}")

if __name__ == "__main__":
    generate_sample_dataset()
