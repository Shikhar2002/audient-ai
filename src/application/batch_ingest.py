import json
import logging
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Optional

logger = logging.getLogger('callradar.batch')

def batch_ingest(
    data_dir: Path,
    create_use_case_fn,  # Factory function to create IngestCallUseCase per worker
    max_workers: int = 4
) -> dict:
    """Process all calls in data_dir/audio/ with metadata from data_dir/metadata/."""
    audio_dir = data_dir / 'audio'
    metadata_dir = data_dir / 'metadata'
    
    if not audio_dir.exists():
        raise FileNotFoundError(f'Audio directory not found: {audio_dir}')
    
    work_items = []
    for audio_file in sorted(audio_dir.glob('*.mp3')):
        call_id = audio_file.stem
        meta_file = metadata_dir / f'{call_id}.json'
        meta = {}
        if meta_file.exists():
            with open(meta_file) as f:
                meta = json.load(f)
        meta.setdefault('id', call_id)
        work_items.append((audio_file, meta))
    
    logger.info(f'Found {len(work_items)} calls to process with {max_workers} workers.')
    
    results = {'processed': 0, 'skipped': 0, 'errors': 0, 'total': len(work_items)}
    
    # Process sequentially for simplicity (multiprocessing with SQLite needs care)
    use_case = create_use_case_fn()
    for audio_file, meta in work_items:
        try:
            use_case.execute(audio_file, meta)
            results['processed'] += 1
        except Exception as e:
            logger.error(f'Failed {meta.get("id")}: {e}')
            results['errors'] += 1
        
        if (results['processed'] + results['errors']) % 50 == 0:
            logger.info(f'Progress: {results["processed"] + results["errors"]}/{results["total"]}')
    
    logger.info(f'Batch complete: {results}')
    return results
