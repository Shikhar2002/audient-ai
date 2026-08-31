from pathlib import Path
from .config import config
from src.adapters.audio.stereo_splitter import FFmpegStereoSplitter
from src.adapters.stt.faster_whisper_engine import FasterWhisperSTT
from src.adapters.persistence.sqlite_repository import SQLiteRepository
from src.application.metrics_extractor import MetricsExtractor
from src.application.ingest_call import IngestCallUseCase
from src.application.feedback_loop import FeedbackLoop

def create_llm_analyzer():
    provider = config.analysis.llm_provider
    if provider == 'gemini':
        from src.adapters.llm.gemini_client import GeminiAnalyzer
        return GeminiAnalyzer(config.analysis.gemini_model)
    elif provider == 'openai':
        from src.adapters.llm.openai_client import OpenAIAnalyzer
        return OpenAIAnalyzer(config.analysis.openai_model)
    elif provider == 'anthropic':
        from src.adapters.llm.anthropic_client import AnthropicAnalyzer
        return AnthropicAnalyzer(config.analysis.anthropic_model)
    else:
        from src.adapters.llm.heuristic_fallback import HeuristicAnalyzer
        return HeuristicAnalyzer()

def create_ingest_use_case(repo=None) -> IngestCallUseCase:
    if repo is None:
        from .database import SessionLocal
        repo = SQLiteRepository(SessionLocal())
    
    splitter = FFmpegStereoSplitter(sample_rate=config.audio.sample_rate)
    stt = FasterWhisperSTT(
        model_size=config.stt.model_size,
        device=config.stt.device,
        compute_type=config.stt.compute_type,
        custom_vocabulary=repo.get_custom_vocabulary() if hasattr(repo, 'get_custom_vocabulary') else []
    )
    llm = create_llm_analyzer()
    metrics_extractor = MetricsExtractor(
        similarity_threshold=config.analysis.repeat_question_similarity_threshold
    )
    
    return IngestCallUseCase(
        splitter=splitter,
        stt=stt,
        llm=llm,
        repo=repo,
        metrics_extractor=metrics_extractor,
        cache_dir=Path(config.storage.cache_dir),
        attention_weights=config.attention_score.weights.model_dump()
    )
