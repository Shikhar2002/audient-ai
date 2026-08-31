import os
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel
from pydantic_settings import BaseSettings
import yaml
from dotenv import load_dotenv

load_dotenv()

class AppConfig(BaseModel):
    name: str = 'Call-Centre Radar'
    version: str = '2.0.0'
    host: str = '0.0.0.0'
    port: int = 8000
    cors_origins: List[str] = ['http://localhost:3000', 'http://localhost:5173']

class StorageConfig(BaseModel):
    data_dir: str = 'callradar-data'
    audio_dir: str = 'callradar-data/audio'
    metadata_dir: str = 'callradar-data/metadata'
    cache_dir: str = 'cache'
    database_url: str = 'sqlite:///callradar.db'

class AudioConfig(BaseModel):
    sample_rate: int = 8000
    agent_channel: str = 'left'
    customer_channel: str = 'right'
    vad_min_silence_ms: int = 400
    silence_db_threshold: float = -45.0
    interruption_overlap_ms: int = 500

class STTConfig(BaseModel):
    engine: str = 'faster-whisper'
    model_size: str = 'base'
    device: str = 'cpu'
    compute_type: str = 'int8'
    word_timestamps: bool = True
    condition_on_previous_text: bool = False

class AnalysisConfig(BaseModel):
    llm_provider: str = 'gemini'
    gemini_model: str = 'gemini-2.5-flash'
    openai_model: str = 'gpt-4o-mini'
    anthropic_model: str = 'claude-3-5-haiku-20241022'
    max_summary_words: int = 40
    citation_fuzzy_match_threshold: float = 0.85
    repeat_question_similarity_threshold: float = 0.82
    council_enabled: bool = False

class AttentionWeights(BaseModel):
    unresolved: int = 35
    negative_mood_shift: int = 25
    agent_mood_decline: int = 10
    empathy_gap: int = 10
    repeat_question: int = 15
    long_silence_gap: int = 15
    abnormal_handle_time: int = 10

class AttentionScoreConfig(BaseModel):
    weights: AttentionWeights = AttentionWeights()
    silence_threshold_ms: int = 90000
    abnormal_handle_max_ms: int = 600000
    abnormal_handle_min_ms: int = 45000

class BurnoutConfig(BaseModel):
    consecutive_high_risk_threshold: int = 3
    high_risk_score_min: int = 60
    lookback_calls: int = 10

class Settings(BaseSettings):
    app: AppConfig = AppConfig()
    storage: StorageConfig = StorageConfig()
    audio: AudioConfig = AudioConfig()
    stt: STTConfig = STTConfig()
    analysis: AnalysisConfig = AnalysisConfig()
    attention_score: AttentionScoreConfig = AttentionScoreConfig()
    burnout: BurnoutConfig = BurnoutConfig()

def load_config(config_path: str = 'config.yaml') -> Settings:
    """Load config from YAML file, falling back to defaults."""
    path = Path(config_path)
    if path.exists():
        with open(path) as f:
            data = yaml.safe_load(f) or {}
        return Settings(**data)
    return Settings()

# Global config singleton
config = load_config()
