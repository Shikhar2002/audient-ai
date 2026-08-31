import hashlib
import logging
from pathlib import Path
from typing import Optional
from src.domain.ports.audio_splitter_port import AudioSplitter
from src.domain.ports.stt_port import STTEngine
from src.domain.ports.llm_port import LLMAnalyzer
from src.domain.ports.repository_port import CallRepository
from src.domain.entities.call import Call
from .turn_merger import merge_turns
from .metrics_extractor import MetricsExtractor
from .score_attention import calculate_attention_score

logger = logging.getLogger('callradar.ingest')

class IngestCallUseCase:
    def __init__(
        self,
        splitter: AudioSplitter,
        stt: STTEngine,
        llm: LLMAnalyzer,
        repo: CallRepository,
        metrics_extractor: MetricsExtractor,
        cache_dir: Path = Path('cache'),
        attention_weights: dict = None
    ):
        self.splitter = splitter
        self.stt = stt
        self.llm = llm
        self.repo = repo
        self.metrics_extractor = metrics_extractor
        self.cache_dir = cache_dir
        self.attention_weights = attention_weights
    
    def execute(
        self,
        audio_path: Path,
        metadata: dict,
        force_reprocess: bool = False
    ) -> str:
        """Process a single call. Returns call_id."""
        call_id = metadata.get('id', audio_path.stem)
        content_hash = self._hash_file(audio_path)
        
        # Idempotency check
        if not force_reprocess:
            existing = self.repo.get_call(call_id)
            if existing and existing.content_hash == content_hash and existing.pipeline_status == 'done':
                logger.info(f'Call {call_id} already processed (hash match). Skipping.')
                return call_id
        
        customer_name = metadata.get('customer_name', 'Unknown Customer')
        agent_name = metadata.get('agent_name', 'Unknown Agent')
        customer_id = metadata.get('customer_id', customer_name.lower().replace(' ', '_'))
        agent_id = metadata.get('agent_id', agent_name.lower().replace(' ', '_'))
        
        # Ensure customer and agent exist
        self.repo.get_or_create_customer(customer_id, customer_name)
        self.repo.get_or_create_agent(agent_id, agent_name)
        
        # Create/update call record
        call = Call(
            id=call_id, customer_id=customer_id, agent_id=agent_id,
            audio_path=str(audio_path), content_hash=content_hash,
            pipeline_status='processing'
        )
        if metadata.get('start_time'):
            from datetime import datetime
            try:
                call.start_time = datetime.fromisoformat(str(metadata['start_time']).replace('Z', '+00:00'))
            except (ValueError, TypeError):
                pass
        
        self.repo.save_call(call)
        
        try:
            # 1. Audio split
            call_cache = self.cache_dir / call_id
            call_cache.mkdir(parents=True, exist_ok=True)
            agent_wav, customer_wav = self.splitter.demux(audio_path, call_id, call_cache)
            
            # 2. STT
            agent_segments = self.stt.transcribe(agent_wav)
            customer_segments = self.stt.transcribe(customer_wav)
            
            # 3. Merge turns
            turns, interruptions = merge_turns(agent_segments, customer_segments)
            self.repo.save_turns(call_id, turns)

            # Auto-detect names if generic
            from .speaker_identifier import extract_spoken_names
            detected_agent, detected_customer = extract_spoken_names(turns)
            if detected_agent and ('Live' in agent_name or 'Unknown' in agent_name or 'Senior' in agent_name):
                agent_name = detected_agent
                agent_id = agent_name.lower().replace(' ', '_')
                self.repo.get_or_create_agent(agent_id, agent_name)
                call.agent_id = agent_id
                self.repo.save_call(call)
            
            if detected_customer and ('Live' in customer_name or 'Unknown' in customer_name or 'Demo' in customer_name):
                customer_name = detected_customer
                customer_id = customer_name.lower().replace(' ', '_')
                self.repo.get_or_create_customer(customer_id, customer_name)
                call.customer_id = customer_id
                self.repo.save_call(call)
            
            # 4. Extract metrics
            metrics = self.metrics_extractor.extract(turns, interruptions)
            self.repo.save_metrics(call_id, metrics)
            
            # 5. LLM analysis
            analysis = self.llm.analyze(call_id, customer_name, agent_name, turns, metrics)
            
            # 6. Score attention
            score = calculate_attention_score(metrics, analysis, self.attention_weights)
            analysis.attention_score = score.score
            analysis.attention_breakdown = score.breakdown
            analysis.primary_reason = score.primary_reason
            analysis.metrics = metrics
            
            # 7. Persist
            self.repo.save_analysis(analysis)
            self.repo.save_mood_points(call_id, analysis.mood_timeline)
            self.repo.save_citations(call_id, analysis.citations)
            self.repo.update_call_status(call_id, 'done')
            
            logger.info(f'Call {call_id} processed. Score: {score.score}')
            return call_id
            
        except Exception as e:
            logger.error(f'Pipeline error for {call_id}: {e}', exc_info=True)
            self.repo.update_call_status(call_id, 'error')
            raise
    
    @staticmethod
    def _hash_file(path: Path) -> str:
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                h.update(chunk)
        return h.hexdigest()
