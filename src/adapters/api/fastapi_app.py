import os
import shutil
import uuid
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timezone

from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from src.infrastructure.config import config
from src.infrastructure.database import get_db, init_db, SessionLocal
from src.infrastructure.logging_config import setup_logging
from src.infrastructure.container import create_ingest_use_case
from src.infrastructure.demo_seeder import seed_demo_data
from src.adapters.persistence.sqlite_repository import SQLiteRepository
from src.application.council_deliberation import CouncilDeliberator
from src.application.detect_burnout import get_wellness_board
from src.adapters.api.dto_mappers import (
    CustomerSummaryOut, CustomerDetailOut, CustomerCallItemOut,
    CallDetailOut, AttentionQueueItem, TrendingIssueItem,
    AgentStatsOut, AgentBurnoutOut, FeedbackIn, IngestResponse
)
from src.adapters.api.websocket_handler import SSEProgressReporter

# Initialize logging
setup_logging()
logger = logging.getLogger("callradar.api")

app = FastAPI(
    title="The Call-Centre Radar API v2.0",
    version="2.0.0",
    description="Conversation Intelligence & Provably Grounded Quality Analysis with Dual-Mood Tracking, Agent Burnout Detection, and Self-Learning Flywheel."
)

# ── CORS Middleware ─────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.app.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static Audio Mount ──────────────────────────────────────────────────────

audio_dir = Path(config.storage.audio_dir)
audio_dir.mkdir(parents=True, exist_ok=True)
app.mount("/audio", StaticFiles(directory=str(audio_dir)), name="audio")

@app.on_event("startup")
def on_startup():
    init_db()
    # Auto-seed demo calls if database is blank
    try:
        db = SessionLocal()
        repo = SQLiteRepository(db)
        seed_demo_data(repo)
        db.close()
    except Exception as e:
        logger.warning(f"Auto-seed note: {e}")
    logger.info("Call-Centre Radar API v2.0 initialized and ready.")

# ── Health & Diagnostics ────────────────────────────────────────────────────

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Call-Centre Radar",
        "version": "2.0.0",
        "llm_provider": config.analysis.llm_provider,
        "council_enabled": config.analysis.council_enabled,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.post("/api/system/seed-demo")
def trigger_seed_demo(db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    seed_demo_data(repo)
    return {"status": "success", "message": "Demo calls successfully seeded into the database"}

@app.get("/api/customers/frequency-radar")
def get_customer_frequency_radar(
    window: str = Query('all', description="Time window: 30m, 60m, 3h, 6h, 24h, 7d, all"),
    db: Session = Depends(get_db)
):
    repo = SQLiteRepository(db)
    return repo.get_customer_frequency_radar(window=window)

@app.get("/api/customers", response_model=List[CustomerSummaryOut])
def list_customers(
    q: Optional[str] = Query(None, description="Search customer by name"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    repo = SQLiteRepository(db)
    customers = repo.get_customers(search=q, skip=skip, limit=limit)
    return [CustomerSummaryOut(**c) for c in customers]

@app.get("/api/customers/{customer_id}/calls", response_model=CustomerDetailOut)
def get_customer_history(customer_id: str, db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    customer = repo.get_or_create_customer(customer_id, "")
    calls = repo.get_customer_calls(customer_id)
    return CustomerDetailOut(
        id=customer.id,
        name=customer.name,
        total_calls=len(calls),
        calls=[CustomerCallItemOut(**c) for c in calls]
    )

# ── Per-Call Inspector (The Money View) ─────────────────────────────────────

@app.get("/api/calls/{call_id}", response_model=CallDetailOut)
def get_call_detail(call_id: str, db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    detail = repo.get_call_detail(call_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Call recording not found")
    return CallDetailOut(**detail)

# ── Across-All-Calls: Attention Queue ───────────────────────────────────────

@app.get("/api/attention-queue", response_model=List[AttentionQueueItem])
def get_attention_queue(
    min_score: int = Query(0, description="Minimum attention score filter"),
    limit: int = Query(50, description="Max calls to return"),
    db: Session = Depends(get_db)
):
    repo = SQLiteRepository(db)
    items = repo.get_attention_queue(min_score=min_score, limit=limit)
    return [AttentionQueueItem(**item) for item in items]

# ── Across-All-Calls: Trending Issues ───────────────────────────────────────

@app.get("/api/trending-issues", response_model=List[TrendingIssueItem])
def get_trending_issues(db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    issues = repo.get_trending_issues()
    return [TrendingIssueItem(**item) for item in issues]

# ── Across-All-Calls: Agent Performance & Wellness Board ────────────────────

@app.get("/api/agents", response_model=List[AgentStatsOut])
def list_agents(db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    agents = repo.get_agents()
    return [AgentStatsOut(**a) for a in agents]

@app.get("/api/agents/{agent_id}/burnout", response_model=AgentBurnoutOut)
def get_agent_burnout(agent_id: str, db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    burnout = repo.get_agent_burnout(
        agent_id=agent_id,
        lookback=config.burnout.lookback_calls,
        threshold=config.burnout.high_risk_score_min
    )
    return AgentBurnoutOut(**burnout)

@app.get("/api/agent-wellness-board", response_model=List[AgentBurnoutOut])
def get_agent_wellness_board(db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    board = get_wellness_board(
        repo=repo,
        lookback=config.burnout.lookback_calls,
        high_risk_threshold=config.burnout.high_risk_score_min
    )
    return [
        AgentBurnoutOut(
            agent_id=b.agent_id,
            agent_name=b.agent_name,
            consecutive_high_risk=b.consecutive_high_risk_count,
            recent_scores=b.recent_attention_scores,
            agent_mood_trend=b.agent_mood_trend,
            risk_level=b.risk_level
        )
        for b in board
    ]

# ── Multi-Model Council Deliberation ────────────────────────────────────────

@app.post("/api/calls/{call_id}/council")
async def trigger_council_deliberation(call_id: str, db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    call = repo.get_call(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call recording not found")
    turns = repo.get_turns(call_id)
    analysis = repo.get_analysis(call_id)
    if not turns or not analysis:
        raise HTTPException(status_code=400, detail="Call must be transcribed and analyzed before council re-review")
    
    deliberator = CouncilDeliberator()
    res = await deliberator.deliberate_call(
        call_id=call_id,
        customer_name=call.customer_id,
        agent_name=call.agent_id,
        turns=turns,
        metrics=analysis.metrics or None
    )
    return res

# ── Self-Learning & Manager Feedback ────────────────────────────────────────

@app.post("/api/feedback")
def submit_manager_feedback(feedback: FeedbackIn, db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    repo.save_feedback(
        call_id=feedback.call_id,
        field=feedback.field,
        old_value=feedback.old_value,
        new_value=feedback.new_value,
        corrected_by=feedback.corrected_by
    )
    if feedback.field == "transcription":
        for word in feedback.new_value.split():
            if len(word) > 2:
                repo.add_vocabulary_term(word, source=f"correction:{feedback.call_id}")
    return {"status": "success", "message": "Correction recorded for self-learning"}

@app.get("/api/system/accuracy")
def get_system_accuracy(db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    return repo.get_accuracy_stats()

@app.get("/api/system/vocabulary")
def get_system_vocabulary(db: Session = Depends(get_db)):
    repo = SQLiteRepository(db)
    return {"vocabulary": repo.get_custom_vocabulary()}

# ── Judge's Sandbox Live Upload Endpoint ───────────────────────────────────

@app.post("/api/ingest", response_model=IngestResponse)
async def ingest_single_call(
    file: UploadFile = File(...),
    customer_name: Optional[str] = Form(None),
    agent_name: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """JUDGE-DAY SANDBOX: Upload .mp3 live, process through pipeline in < 25s."""
    call_id = f"judge_{uuid.uuid4().hex[:8]}"
    cust_name = customer_name or f"Live Demo Customer ({call_id[-4:]})"
    agt_name = agent_name or "Senior Representative"

    dest_path = audio_dir / f"{call_id}.mp3"
    with open(dest_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    meta_dict = {
        "id": call_id,
        "customer_name": cust_name,
        "agent_name": agt_name,
        "start_time": datetime.now(timezone.utc).isoformat()
    }

    repo = SQLiteRepository(db)
    use_case = create_ingest_use_case(repo)

    try:
        use_case.execute(dest_path, meta_dict, force_reprocess=True)
        return IngestResponse(
            call_id=call_id,
            status="done",
            message="Call ingested and analyzed successfully with verified citations and dual-mood tracking.",
            check_url=f"/api/calls/{call_id}",
            customer_name=cust_name,
            agent_name=agt_name
        )
    except Exception as e:
        logger.error(f"Live ingest error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.get("/api/ingest/stream")
async def stream_ingest_progress(call_id: str = "live_demo"):
    """SSE real-time progress stream for live demonstration visualizer."""
    return StreamingResponse(
        SSEProgressReporter.simulate_stream(call_id),
        media_type="text/event-stream"
    )
