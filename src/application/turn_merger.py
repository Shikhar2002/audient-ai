from typing import List, Tuple
from src.domain.entities.turn import TranscriptSegment, Turn

def merge_turns(
    agent_segments: List[TranscriptSegment],
    customer_segments: List[TranscriptSegment],
    interruption_threshold_ms: int = 500
) -> Tuple[List[Turn], int]:
    """Merge agent and customer segments into strict chronological one-by-one turns.
    Returns: (sorted_turns, interruption_count)"""
    raw = []
    for seg in agent_segments:
        raw.append(('agent', int(seg.start * 1000), int(seg.end * 1000), seg.text, seg.words))
    for seg in customer_segments:
        raw.append(('customer', int(seg.start * 1000), int(seg.end * 1000), seg.text, seg.words))
    
    # Sort strictly chronologically by start time
    raw.sort(key=lambda x: x[1])
    
    # Detect interruptions and clean up turn boundaries
    interruptions = 0
    cleaned_items = []
    
    for i, (speaker, start, end, text, words) in enumerate(raw):
        if not text.strip():
            continue
            
        # Ensure start < end
        if end <= start:
            end = start + max(1000, len(text.split()) * 300)
            
        # If this turn starts before the previous turn ends, adjust boundary if different speakers
        if cleaned_items:
            prev_speaker, prev_start, prev_end, prev_text, prev_words = cleaned_items[-1]
            if start < prev_end:
                overlap = prev_end - start
                if overlap > interruption_threshold_ms:
                    interruptions += 1
                
                # If different speakers, bound the previous turn end so they don't overlap in speaking view
                if speaker != prev_speaker and prev_end > start + 200:
                    cleaned_items[-1] = (prev_speaker, prev_start, max(prev_start + 500, start - 50), prev_text, prev_words)
                    
        cleaned_items.append((speaker, start, end, text.strip(), words))
    
    turns = []
    for i, (speaker, start, end, text, words) in enumerate(cleaned_items):
        turns.append(Turn(
            turn_index=i,
            speaker=speaker,
            start_ms=start,
            end_ms=end,
            text=text,
            words=words
        ))
    
    return turns, interruptions
