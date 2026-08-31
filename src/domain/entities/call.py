from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime

@dataclass
class Call:
    id: str
    customer_id: str
    agent_id: str
    audio_path: str
    content_hash: str
    pipeline_status: str = 'pending'  # pending|processing|done|error
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
