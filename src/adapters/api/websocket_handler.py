import json
import asyncio
from typing import AsyncGenerator

class SSEProgressReporter:
    """Server-Sent Events (SSE) progress streamer for live sandbox ingest."""

    @staticmethod
    def format_event(event_type: str, data: dict) -> str:
        payload = {"stage": event_type, **data}
        return f"data: {json.dumps(payload)}\n\n"

    @classmethod
    async def simulate_stream(cls, call_id: str) -> AsyncGenerator[str, None]:
        stages = [
            ("splitting_stereo", {"message": "Demuxing stereo channels (Left=Agent, Right=Customer)...", "progress": 15}),
            ("transcribing_agent", {"message": "Running STT on Agent audio with word-level timestamps...", "progress": 40}),
            ("transcribing_customer", {"message": "Running STT on Customer audio with word-level timestamps...", "progress": 65}),
            ("merging_dialogue", {"message": "Aligning dialogue turns and detecting interruptions...", "progress": 75}),
            ("analyzing_llm", {"message": "Analyzing intent, dual-mood timeline, and resolution status...", "progress": 85}),
            ("validating_citations", {"message": "Fuzzy-verifying quote timestamps against audio transcript...", "progress": 95}),
            ("complete", {"message": "Analysis ready with verified citations!", "progress": 100, "call_id": call_id})
        ]
        for stage, data in stages:
            yield cls.format_event(stage, data)
            await asyncio.sleep(0.3)
