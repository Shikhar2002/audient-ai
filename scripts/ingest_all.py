import sys
import argparse
import logging
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.infrastructure.config import config
from src.infrastructure.database import init_db, SessionLocal
from src.infrastructure.logging_config import setup_logging
from src.infrastructure.container import create_ingest_use_case
from src.adapters.persistence.sqlite_repository import SQLiteRepository
from src.application.batch_ingest import batch_ingest

def main():
    parser = argparse.ArgumentParser(description="Call-Centre Radar Batch Ingest Pipeline")
    parser.add_argument("--data-dir", default=config.storage.data_dir, help="Directory containing audio/ and metadata/ subdirs")
    parser.add_argument("--workers", type=int, default=4, help="Parallel worker processes")
    args = parser.parse_args()

    setup_logging()
    logger = logging.getLogger("callradar.batch_runner")
    logger.info("Initializing Call-Centre Radar database...")
    init_db()

    data_path = Path(args.data_dir)
    if not data_path.exists():
        logger.error(f"Data directory not found at {data_path.resolve()}")
        sys.exit(1)

    def use_case_factory():
        db = SessionLocal()
        repo = SQLiteRepository(db)
        return create_ingest_use_case(repo)

    logger.info(f"Starting batch ingestion from {data_path.resolve()}...")
    summary = batch_ingest(data_path, use_case_factory, max_workers=args.workers)
    logger.info(f"Ingestion finished: {summary}")

if __name__ == "__main__":
    main()
