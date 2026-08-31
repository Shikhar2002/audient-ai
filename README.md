# 📡 Audient AI

> **Enterprise Conversation Intelligence & Grounded Quality Assurance System for Telephony Support Calls**
> *(Built for The Call-Centre Radar Challenge)*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React 18](https://img.shields.io/badge/React-18.2.0-61DAFB.svg?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.2-3178C6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![faster-whisper](https://img.shields.io/badge/STT-faster--whisper-7C3AED.svg)](https://github.com/SYSTRAN/faster-whisper)
[![Tailwind CSS](https://img.shields.io/badge/TailwindCSS-3.4-38B2AC.svg?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Clean Architecture](https://img.shields.io/badge/Architecture-Clean%20%2F%20Hexagonal-22C55E.svg)](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)

---

## 📋 Problem Statement & Mission

Every service business records its support calls *"for quality purposes"* — and then nobody listens to them. A support manager responsible for **300 calls a day** can personally review perhaps five. The customer whose mood turned by minute two, the call that sounded resolved but was not, the question the agent had to repeat three times, and the complaint that surfaced nine times this week — all of it sits locked inside raw audio recordings without reaching anyone who can act.

**Audient AI** is a full-stack conversation intelligence platform engineered specifically for raw **8 kHz stereo telephone recordings**. Starting directly from the audio files as they come off the PBX phone system, it reconstructs turn-by-turn spoken dialogue, extracts provably grounded intelligence with exact timestamps and quoted evidence, tracks customer frustration and agent wellness, and provides a manager copilot dashboard to triage calls needing immediate attention.

---

## 🏆 Key Capabilities

### 1. 🎙️ Raw Audio to Synchronized Conversational Text
* **100% Deterministic Stereo Demuxing**: Natively separates dual-channel audio (`Left Channel = Representative`, `Right Channel = Customer`) using FFmpeg, achieving mathematical spatial diarization certainty without machine learning clustering drift.
* **Word-Level Speech-to-Text (`faster-whisper`)**: Generates exact millisecond timestamps per word with silence-gap detection ($>0.45\text{s}$) to split dialogue into atomic back-and-forth conversational turns.
* **Automated Spoken Speaker Discovery**: Automatically detects customer and representative names from opening conversational self-introductions if metadata is omitted.

### 2. 🧠 Provably Grounded Call Intelligence (Per Call)
* **Customer Intent**: Identifies what the customer wanted in 2–5 words.
* **Issue Categorization**: Standardized banking taxonomies (*Billing Dispute, Card Fraud, Loan Query, Account Access, Complaint Escalation*).
* **Dual-Mood Trajectory & Exact Shift Point**: Tracks sentiment across every turn for **both** the customer and the agent (-2 to +2 scale), pinning the exact millisecond where the customer's mood shifted.
* **Resolution Status**: Rigorously verified boolean (`true` only if explicitly confirmed fixed or customer expresses satisfaction).
* **$\le 40$-Word Summary**: Strictly enforced via constructor-level value object truncation.
* **Anti-Hallucination Citation Gate**: Every AI judgment is linked to an exact timestamp and verbatim quoted text. Citations are verified using RapidFuzz fuzzy token matching ($\ge 0.85$); any ungrounded claim is dropped to eliminate scoring penalties.

### 3. 📊 High-Level Supervisory Intelligence (Across All Calls)
* **Ranked Manager Attention Queue (0–100 Rubric)**: A transparent, auditable quality rubric (unresolved issues `+35`, negative mood drop `+25`, agent stress `+10`, empathy gap `+10`, repeated questions `+15`, extended silence `+15`, abnormal duration `+10`).
* **Customer Repeat Frequency & Frustration Radar**: Real-time rolling window filters (**Last 30 Min**, **Last 60 Min**, **Last 3 Hours**, **Last 6 Hours**, **Today (24h)**, **This Week (7d)**) tracking repeat contact velocity and customer frustration trajectories.
* **Trending Support Issues**: Period-over-period volume comparisons, delta percentages, and resolution benchmarks with high-contrast data visualization.
* **Agent QA & Wellness Board**: Volume metrics, average handle times, resolution rates, repeat question frequencies, and automated burnout detection for agents handling $\ge 3$ consecutive high-risk calls.
* **Self-Learning Flywheel**: Manager review corrections feed directly back into a custom domain vocabulary and dynamically calibrate STT prompts and accuracy metrics.

### 4. 💬 WhatsApp-Style Conversational UI
* **Interactive Chat Flow**: Representative messages aligned left in white bubbles; Customer messages aligned right in WhatsApp-tinted green bubbles with timestamp chips and double checkmarks (`✓✓`).
* **Live Audio-Transcript Synchronization**: The active spoken bubble highlights with an animated `🔊 Speaking` indicator in real-time sync with the audio scrubber.
* **1-Click Click-to-Seek**: Clicking any chat bubble or citation marker instantly jumps the audio player and waveform to that exact spoken millisecond.

---

## 🏗️ Clean Architecture

The codebase strictly follows **Hexagonal / Clean Architecture** principles with Dependency Inversion:

```
c:/Antigravity-Workspace/project2-codebase/
├── src/
│   ├── domain/                          # Domain Layer (Zero external dependencies)
│   │   ├── entities/                    # Call, Customer, Agent, Turn, CallAnalysis, Citation
│   │   ├── value_objects/               # MoodScore, AttentionScore, Summary40, BurnoutSignal
│   │   └── ports/                       # Protocols: STTEngine, LLMAnalyzer, CallRepository, AudioSplitter
│   │
│   ├── application/                     # Application Layer (Pure business use cases)
│   │   ├── ingest_call.py               # Single-call pipeline orchestrator
│   │   ├── batch_ingest.py              # Parallel batch processing engine
│   │   ├── speaker_identifier.py        # Spoken name entity extractor
│   │   ├── turn_merger.py               # Strict chronological turn interleaving
│   │   ├── metrics_extractor.py         # Code-level acoustic metrics & repeat question detector
│   │   ├── score_attention.py           # 100-point deterministic attention rubric
│   │   ├── detect_burnout.py            # Agent burnout & fatigue detection
│   │   ├── feedback_loop.py             # Self-learning correction ingestion
│   │   └── council_deliberation.py      # Multi-model LLM consensus deliberation
│   │
│   ├── adapters/                        # Adapters Layer (Implements domain ports)
│   │   ├── audio/stereo_splitter.py     # FFmpeg stereo channel demuxer
│   │   ├── stt/faster_whisper_engine.py # faster-whisper with word-level pause splitting
│   │   ├── llm/                         # Gemini 2.5 Flash, OpenAI, Claude, Heuristic fallback
│   │   │   ├── gemini_client.py         # Direct REST HTTP client with local fallback
│   │   │   ├── citation_validator.py    # RapidFuzz anti-hallucination verification gate
│   │   │   └── heuristic_fallback.py    # 100% offline acoustic & keyword NLP analyzer
│   │   ├── persistence/                 # SQLAlchemy 2.0 ORM + SQLite repository
│   │   └── api/                         # FastAPI REST routes & DTO mappers
│   │
│   └── infrastructure/                  # Infrastructure Layer (Config, DB, Container)
│       ├── config.py                    # Pydantic Settings with .env auto-load
│       ├── database.py                  # SQLite database engine & session maker
│       └── container.py                 # Dependency injection factory
│
├── frontend/                            # Modern React 18 + TypeScript + Tailwind CSS UI
│   ├── src/
│   │   ├── components/                  # Bento Grid UI components
│   │   │   ├── AttentionQueue.tsx       # Ranked manager triage queue with morning briefing
│   │   │   ├── CustomerDirectory.tsx    # Customer Repeat Frequency & Frustration Radar
│   │   │   ├── CustomerDetail.tsx       # Multi-call history timeline
│   │   │   ├── AudioTranscriptSync.tsx  # WhatsApp-style synchronized chat & audio player
│   │   │   ├── WaveformVisualizer.tsx   # Interactive scrubber with citation markers
│   │   │   ├── DualMoodTimeline.tsx     # Dual customer vs agent sentiment graph
│   │   │   ├── TrendingIssues.tsx       # Support topic benchmarks with high-contrast charts
│   │   │   ├── AgentPerformance.tsx     # Agent QA scorecard
│   │   │   ├── WellnessBoard.tsx        # Agent burnout & consecutive escalation monitor
│   │   │   ├── SystemDiagnostics.tsx    # Self-learning flywheel & accuracy stats
│   │   │   └── JudgeSandboxModal.tsx    # Live drag-and-drop ingestion sandbox
│   │   ├── api.ts                       # Axios API client
│   │   └── types.ts                     # TypeScript data interfaces
│   └── package.json
│
├── scripts/
│   ├── generate_sample_data.py          # Synthetic dataset generator
│   └── ingest_all.py                    # Batch ingestion script
│
├── tests/                               # Comprehensive Automated Test Suite
│   ├── unit/                            # Attention scorer, citation validator, mood tracker
│   ├── integration/                     # Full pipeline persistence & retrieval
│   └── e2e/                             # End-to-end FastAPI API test suite
│
├── requirements.txt                     # Python dependencies
└── README.md
```

---

## 🚀 Step-by-Step Setup Guide (Run from Scratch)

### 1. Prerequisites
- **Python 3.10+** (Python 3.10, 3.11, 3.12, 3.13 supported)
- **Node.js 18+** & `npm`
- **FFmpeg** (installed and available on system PATH)

---

### 2. Backend Setup & Ingestion

```bash
# 1. Clone or navigate to the repository
cd project2-codebase

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. (Optional) Configure Gemini API Key
# The system runs 100% Keyless offline by default.
# If you have a free Google Gemini key, paste it in .env:
# GEMINI_API_KEY=AIzaSy...

# 4. Ingest audio recordings into SQLite database
# Process all calls in callradar-data/ (or generate sample data if running standalone):
python scripts/ingest_all.py --data-dir callradar-data --workers 4

# 5. Start the FastAPI backend server
uvicorn src.adapters.api.fastapi_app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be live at `http://localhost:8000`.  
Interactive API Swagger documentation is available at `http://localhost:8000/docs`.

---

### 3. Frontend Setup

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install Node dependencies
npm install

# 3. Start development server
npm run dev
```

Open your browser at **`http://localhost:5173`**.

---

## 🧪 Live Demonstration & Judge's Sandbox

To test any unindexed call recording live during evaluation:

1. Click the **"Judge Sandbox"** button in the top navigation bar.
2. Drag and drop any raw `.mp3` or `.wav` recording.
3. *(Optional)* Leave Customer and Representative names blank — the AI will automatically extract their names from the spoken voice dialogue.
4. Click **"Run Live Pipeline & Ground Citations"**.
5. The audio is demuxed, transcribed with word-level pause detection, analyzed for dual mood and resolution, verified against hallucinations, and opened directly in the **WhatsApp-Style Inspector** in **$< 25$ seconds**.

---

## 🔌 Core API Endpoints

| Endpoint | Method | Description |
|:---|:---:|:---|
| `/api/calls/{call_id}` | `GET` | Returns full call details: WhatsApp transcript with word timings, intent, dual mood timeline, resolution, $\le 40$-word summary, attention score, and RapidFuzz verified citations. |
| `/api/attention-queue` | `GET` | Returns ranked 0–100 attention queue for manager review with breakdown factors. |
| `/api/customers/frequency-radar` | `GET` | Returns customer repeat contact frequency across `30m`, `60m`, `3h`, `6h`, `24h`, `7d` with frustration trajectories. |
| `/api/customers` | `GET` | Lists all customer profiles with total call volume and risk level. |
| `/api/customers/{id}/calls` | `GET` | Returns complete multi-call history timeline for a specific customer. |
| `/api/trending-issues` | `GET` | Returns support category trends with period-over-period benchmark comparisons. |
| `/api/agents` | `GET` | Returns agent QA scorecard (volume, handle times, resolution rate, repeat questions). |
| `/api/agent-wellness-board` | `GET` | Returns agent burnout risk signals based on consecutive high-risk calls. |
| `/api/ingest` | `POST` | Live ingestion endpoint for raw `.mp3`/`.wav` upload with automated speech diarization. |
| `/api/feedback` | `POST` | Manager feedback endpoint that dynamically learns custom vocabulary terms. |
| `/api/system/accuracy` | `GET` | Returns system accuracy metrics and correction analytics. |

---

## 🔬 Automated Test Suite

Run the full automated test suite covering unit tests, integration tests, and end-to-end API tests:

```bash
# Run all 16 tests
python -m unittest discover -s tests -v
```

All 16 tests validate:
- 100% deterministic attention score calculations.
- RapidFuzz citation ground-truth validation (dropping ungrounded quotes).
- Strict $\le 40$-word summary enforcement.
- Agent burnout detection thresholds.
- End-to-end database persistence, indexing, and API retrieval.

---

## 📄 License
MIT License. Built for Conversation Intelligence & Contact Center Quality Assurance.
