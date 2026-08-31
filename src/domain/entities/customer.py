from dataclasses import dataclass
from typing import Optional

@dataclass
class Customer:
    id: str
    name: str
    risk_level: str = 'low'  # low|medium|high
