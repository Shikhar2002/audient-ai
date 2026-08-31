import logging
from datetime import datetime, timedelta
from src.adapters.persistence.sqlite_repository import SQLiteRepository
from src.domain.entities.call import Call
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import CallAnalysis, MoodPoint, Citation, CallMetrics

logger = logging.getLogger("callradar.seeder")

DEMO_CALLS = [
    # ── Harvey Specter: 3 calls in last 3 hours (Severe Escalation) ─────────────
    {
        "id": "call_1005",
        "customer_id": "c_harvey_specter",
        "customer_name": "Harvey Specter",
        "agent_id": "a_sarah_jenkins",
        "agent_name": "Sarah Jenkins",
        "category": "complaint_escalation",
        "intent": "Inquire about delayed $50k international wire",
        "resolved": False,
        "summary": "Commercial customer called first time inquiring about missing $50,000 wire to London. Told to wait for afternoon clearing batch.",
        "attention_score": 65,
        "primary_reason": "High-value wire delay with delayed clearing",
        "relative_minutes_ago": 150, # 2.5 hours ago
        "turns": [
            (0, "agent", 0, 2000, "Commercial Desk, Sarah speaking."),
            (1, "customer", 2200, 6500, "Hi Sarah, my firm sent a $50k wire to London 2 hours ago. Has it cleared?"),
            (2, "agent", 6800, 10500, "Wires after 8:30 AM are queued for the 2 PM batch. It will process then."),
            (3, "customer", 10800, 13500, "Okay, please ensure it goes out on time.")
        ],
        "mood_timeline": [
            (0, "agent", 0, 0, False),
            (1, "customer", 0, 2200, False),
            (2, "agent", 0, 6800, False),
            (3, "customer", 0, 10800, False)
        ],
        "citations": [
            ("intent", 1, "firm sent a $50k wire to London 2 hours ago", 1.0, 2200)
        ],
        "metrics": (1.0, 300, 0, 0, 14000, 7000, 6700)
    },
    {
        "id": "call_1006",
        "customer_id": "c_harvey_specter",
        "customer_name": "Harvey Specter",
        "agent_id": "a_marcus_vance",
        "agent_name": "Marcus Vance",
        "category": "complaint_escalation",
        "intent": "Second inquiry on pending wire status",
        "resolved": False,
        "summary": "Customer called second time as beneficiary in London reported non-receipt. Customer mood dropped to negative as contract deadline approached.",
        "attention_score": 80,
        "primary_reason": "Repeat inquiry with deteriorating customer frustration",
        "relative_minutes_ago": 55, # 55 mins ago
        "turns": [
            (0, "agent", 0, 2000, "Wire Department, Marcus."),
            (1, "customer", 2200, 7000, "Marcus, I called 2 hours ago about my $50k wire. London still hasn't received it!"),
            (2, "agent", 7200, 11000, "Our batch clearing desk is experiencing heavy volume today sir."),
            (3, "customer", 11200, 15000, "This is jeopardizing an acquisition! I need the SWIFT reference immediately!"),
            (4, "agent", 15300, 18000, "I will request the SWIFT copy from operations.")
        ],
        "mood_timeline": [
            (0, "agent", 0, 0, False),
            (1, "customer", -1, 2200, False),
            (2, "agent", 0, 7200, False),
            (3, "customer", -2, 11200, True),
            (4, "agent", 0, 15300, False)
        ],
        "citations": [
            ("intent", 1, "called 2 hours ago about my $50k wire", 1.0, 2200),
            ("mood_shift", 3, "This is jeopardizing an acquisition", 1.0, 11200)
        ],
        "metrics": (1.1, 250, 1, 0, 18500, 9500, 8800)
    },
    {
        "id": "call_1007",
        "customer_id": "c_harvey_specter",
        "customer_name": "Harvey Specter",
        "agent_id": "a_sarah_jenkins",
        "agent_name": "Sarah Jenkins",
        "category": "complaint_escalation",
        "intent": "Third call demand executive escalation & fee waiver",
        "resolved": False,
        "summary": "Third callback in 3 hours. Customer contract penalty triggered by delayed clearing. Extreme customer frustration and representative fatigue.",
        "attention_score": 95,
        "primary_reason": "3rd callback in 3 hours with severe customer anger",
        "relative_minutes_ago": 15, # 15 mins ago
        "turns": [
            (0, "agent", 0, 2000, "Executive Services, Sarah."),
            (1, "customer", 2200, 7000, "Sarah, your clearing desk completely failed to route our $50k wire!"),
            (2, "agent", 7300, 10800, "Sir, arguing with me will not accelerate London banking hours."),
            (3, "customer", 11000, 16000, "Get your department vice president on this phone right now!"),
            (4, "agent", 16300, 20000, "I am placing you on hold for supervisor escalation.")
        ],
        "mood_timeline": [
            (0, "agent", -1, 0, False),
            (1, "customer", -2, 2200, False),
            (2, "agent", -2, 7300, True),
            (3, "customer", -2, 11000, False),
            (4, "agent", -1, 16300, False)
        ],
        "citations": [
            ("intent", 1, "clearing desk completely failed to route our $50k wire", 1.0, 2200),
            ("resolution", 2, "arguing with me will not accelerate London banking hours", 1.0, 7300)
        ],
        "metrics": (1.2, 150, 2, 0, 20500, 11000, 9300)
    },

    # ── Alex Morgan: 2 calls in last 30 minutes (Billing Dispute) ───────────────
    {
        "id": "call_1001",
        "customer_id": "c_alex_morgan",
        "customer_name": "Alex Morgan",
        "agent_id": "a_sarah_jenkins",
        "agent_name": "Sarah Jenkins",
        "category": "billing_dispute",
        "intent": "Dispute duplicate $149 charge",
        "resolved": False,
        "summary": "Customer charged twice for monthly subscription. Agent unable to process immediate refund due to pending authorization policy.",
        "attention_score": 85,
        "primary_reason": "Unresolved double billing dispute",
        "relative_minutes_ago": 25, # 25 mins ago
        "turns": [
            (0, "agent", 0, 2400, "Thank you for calling Premier Banking, my name is Sarah. How can I assist you today?"),
            (1, "customer", 2600, 7200, "Hi, I see two identical charges of $149 on my checking account from yesterday."),
            (2, "agent", 7500, 11000, "I see both authorizations. Because both are pending, our system will not allow me to issue a refund for 3 days."),
            (3, "customer", 11200, 16000, "That locks up $300 of my grocery money! That is completely unacceptable!")
        ],
        "mood_timeline": [
            (0, "agent", 1, 0, False),
            (1, "customer", 0, 2600, False),
            (2, "agent", 0, 7500, False),
            (3, "customer", -2, 11200, True)
        ],
        "citations": [
            ("intent", 1, "two identical charges of $149 on my checking account", 1.0, 2600),
            ("resolution", 2, "system will not allow me to issue a refund for 3 days", 1.0, 7500)
        ],
        "metrics": (1.1, 400, 2, 0, 16500, 9200, 7100)
    },
    {
        "id": "call_1008",
        "customer_id": "c_alex_morgan",
        "customer_name": "Alex Morgan",
        "agent_id": "a_marcus_vance",
        "agent_name": "Marcus Vance",
        "category": "billing_dispute",
        "intent": "Second callback demanding supervisor override for duplicate charge",
        "resolved": False,
        "summary": "Second callback within 20 minutes. Customer re-escalated duplicate billing issue after previous rep refused pending refund.",
        "attention_score": 88,
        "primary_reason": "Rapid repeat contact within 25 minutes",
        "relative_minutes_ago": 5, # 5 mins ago
        "turns": [
            (0, "agent", 0, 2200, "Executive Escalations, Marcus."),
            (1, "customer", 2400, 6800, "I just got off the phone with Sarah 15 minutes ago regarding your duplicate $149 charge!"),
            (2, "agent", 7000, 10500, "Let me pull up the notes from your previous call Alex."),
            (3, "customer", 10800, 15000, "I need a supervisor to apply an immediate provisional credit right now!")
        ],
        "mood_timeline": [
            (0, "agent", 0, 0, False),
            (1, "customer", -2, 2400, False),
            (2, "agent", 0, 7000, False),
            (3, "customer", -2, 10800, False)
        ],
        "citations": [
            ("intent", 1, "got off the phone with Sarah 15 minutes ago", 1.0, 2400)
        ],
        "metrics": (1.0, 200, 1, 0, 15500, 8000, 7300)
    },

    # ── Rachel Zane: 2 calls today (Account Access Lockout) ──────────────────────
    {
        "id": "call_1004",
        "customer_id": "c_rachel_zane",
        "customer_name": "Rachel Zane",
        "agent_id": "a_sarah_jenkins",
        "agent_name": "Sarah Jenkins",
        "category": "account_access",
        "intent": "Locked online banking password reset failure",
        "resolved": False,
        "summary": "Customer locked out of online account after multiple attempts. Failed security question verification over phone.",
        "attention_score": 75,
        "primary_reason": "Security verification failed, account locked",
        "relative_minutes_ago": 300, # 5 hours ago
        "turns": [
            (0, "agent", 0, 2100, "Customer Care, Sarah speaking."),
            (1, "customer", 2300, 6500, "I have been trying to reset my password for an hour and your portal keeps erroring out!"),
            (2, "agent", 6800, 10000, "Per banking regulations I cannot reset your credentials over the phone.")
        ],
        "mood_timeline": [
            (0, "agent", 0, 0, False),
            (1, "customer", -1, 2300, False),
            (2, "agent", -1, 6800, True)
        ],
        "citations": [
            ("intent", 1, "trying to reset my password for an hour", 1.0, 2300)
        ],
        "metrics": (1.0, 300, 1, 0, 11000, 5500, 5200)
    },
    {
        "id": "call_1009",
        "customer_id": "c_rachel_zane",
        "customer_name": "Rachel Zane",
        "agent_id": "a_marcus_vance",
        "agent_name": "Marcus Vance",
        "category": "account_access",
        "intent": "Inquire about branch appointment for ID verification",
        "resolved": True,
        "summary": "Second callback. Marcus scheduled branch appointment and verified customer identity via temporary SMS verification link.",
        "attention_score": 35,
        "primary_reason": "Resolved via alternative verification flow",
        "relative_minutes_ago": 80, # 1.3 hours ago
        "turns": [
            (0, "agent", 0, 2000, "Support, Marcus speaking."),
            (1, "customer", 2200, 6500, "Hi Marcus, I called earlier about my locked portal. Can you send me a secure ID link?"),
            (2, "agent", 6800, 10000, "Yes Rachel! I have generated a biometric verification link sent directly to your phone."),
            (3, "customer", 10200, 12500, "Great, it worked and I am logged in. Thank you!")
        ],
        "mood_timeline": [
            (0, "agent", 1, 0, False),
            (1, "customer", 0, 2200, False),
            (2, "agent", 1, 6800, False),
            (3, "customer", 2, 10200, True)
        ],
        "citations": [
            ("intent", 1, "called earlier about my locked portal", 1.0, 2200),
            ("resolution", 2, "generated a biometric verification link", 1.0, 6800)
        ],
        "metrics": (1.0, 200, 0, 0, 13000, 6800, 6000)
    },

    # ── Single Resolved Routine Inquiries ──────────────────────────────────────
    {
        "id": "call_1002",
        "customer_id": "c_elena_rostova",
        "customer_name": "Elena Rostova",
        "agent_id": "a_marcus_vance",
        "agent_name": "Marcus Vance",
        "category": "card_fraud_block",
        "intent": "Unblock debit card while traveling abroad in Tokyo",
        "resolved": True,
        "summary": "Customer card blocked during international travel. Verified via two-factor OTP and lifted fraud hold immediately with 14-day travel notice.",
        "attention_score": 20,
        "primary_reason": "Resolved smoothly with high customer satisfaction",
        "relative_minutes_ago": 1200, # 20 hours ago
        "turns": [
            (0, "agent", 0, 2200, "Apex Financial Support, Marcus speaking."),
            (1, "customer", 2400, 7000, "Hello! I am in Tokyo and my card just got declined at a station!"),
            (2, "agent", 7200, 11500, "I have verified your identity via OTP and lifted the restriction with a travel notice."),
            (3, "customer", 11800, 14000, "Thank you so much Marcus! Have a wonderful day!")
        ],
        "mood_timeline": [
            (0, "agent", 1, 0, False),
            (1, "customer", -1, 2400, False),
            (2, "agent", 1, 7200, False),
            (3, "customer", 2, 11800, True)
        ],
        "citations": [
            ("intent", 1, "card just got declined at a station", 1.0, 2400),
            ("resolution", 2, "verified your identity via OTP and lifted the restriction", 1.0, 7200)
        ],
        "metrics": (1.2, 300, 0, 0, 15000, 8000, 6800)
    },
    {
        "id": "call_1003",
        "customer_id": "c_david_miller",
        "customer_name": "David Miller",
        "agent_id": "a_sarah_jenkins",
        "agent_name": "Sarah Jenkins",
        "category": "loan_query",
        "intent": "Mortgage rate lock confirmation",
        "resolved": True,
        "summary": "Customer confirmed 6.125% 30-year fixed rate lock expiration. Agent verified locked rate through end of month.",
        "attention_score": 15,
        "primary_reason": "Routine inquiry answered and verified",
        "relative_minutes_ago": 4500, # ~3 days ago
        "turns": [
            (0, "agent", 0, 2500, "Mortgage Servicing, Sarah speaking."),
            (1, "customer", 2800, 6800, "Hi, I just wanted to confirm that my 6.125% rate lock is still active."),
            (2, "agent", 7100, 11000, "Yes David, your rate is locked until the 28th of this month."),
            (3, "customer", 11200, 13500, "Awesome, appreciate it!")
        ],
        "mood_timeline": [
            (0, "agent", 1, 0, False),
            (1, "customer", 0, 2800, False),
            (2, "agent", 1, 7100, False),
            (3, "customer", 2, 11200, False)
        ],
        "citations": [
            ("intent", 1, "confirm that my 6.125% rate lock is still active", 1.0, 2800),
            ("resolution", 2, "rate is locked until the 28th of this month", 1.0, 7100)
        ],
        "metrics": (1.0, 250, 0, 0, 14000, 7500, 6300)
    }
]

def seed_demo_data(repo: SQLiteRepository):
    """Seed calibrated customer interaction records with repeat contact frequencies."""
    existing_calls = repo.get_attention_queue(limit=20)
    if len(existing_calls) >= 8:
        logger.info(f"Database already contains {len(existing_calls)} active calls. Skipping auto-seed.")
        return

    logger.info("Seeding realistic repeat contact frequency dataset...")
    now = datetime.utcnow()

    for data in DEMO_CALLS:
        call_time = now - timedelta(minutes=data.get("relative_minutes_ago", 60))
        repo.get_or_create_customer(data["customer_id"], data["customer_name"])
        repo.get_or_create_agent(data["agent_id"], data["agent_name"])

        call = Call(
            id=data["id"],
            customer_id=data["customer_id"],
            agent_id=data["agent_id"],
            audio_path=f"audio/{data['id']}.mp3",
            content_hash=f"demo_hash_{data['id']}",
            pipeline_status="done",
            start_time=call_time
        )
        repo.save_call(call)

        turns = [
            Turn(turn_index=t[0], speaker=t[1], start_ms=t[2], end_ms=t[3], text=t[4])
            for t in data["turns"]
        ]
        repo.save_turns(data["id"], turns)

        mood_points = [
            MoodPoint(turn_index=m[0], speaker=m[1], mood_value=m[2], timestamp_ms=m[3], is_shift_point=m[4])
            for m in data["mood_timeline"]
        ]
        citations = [
            Citation(field=c[0], turn_index=c[1], quoted_text=c[2], match_score=c[3], timestamp_ms=c[4])
            for c in data["citations"]
        ]
        m_tup = data["metrics"]
        metrics = CallMetrics(
            talk_time_ratio=m_tup[0],
            longest_silence_ms=m_tup[1],
            interruption_count=m_tup[2],
            repeat_question_count=m_tup[3],
            total_duration_ms=m_tup[4],
            agent_talk_ms=m_tup[5],
            customer_talk_ms=m_tup[6]
        )

        analysis = CallAnalysis(
            call_id=data["id"],
            intent=data["intent"],
            issue_category=data["category"],
            resolved=data["resolved"],
            summary=data["summary"],
            attention_score=data["attention_score"],
            attention_breakdown={"unresolved_issue": 35 if not data["resolved"] else 0, "negative_mood_shift": 25, "agent_mood_decline": 10 if data["attention_score"] > 80 else 0},
            primary_reason=data["primary_reason"],
            mood_shift_turn_index=3 if data["attention_score"] >= 75 else None,
            mood_shift_timestamp_ms=11000 if data["attention_score"] >= 75 else None,
            mood_timeline=mood_points,
            citations=citations,
            metrics=metrics
        )

        repo.save_analysis(analysis)
        repo.save_mood_points(data["id"], mood_points)
        repo.save_citations(data["id"], citations)
        repo.save_metrics(data["id"], metrics)

    # Seed custom vocabulary
    repo.add_vocabulary_term("chargeback", "initial_lexicon")
    repo.add_vocabulary_term("overdraft", "initial_lexicon")
    repo.add_vocabulary_term("escrow", "initial_lexicon")
    repo.add_vocabulary_term("clearinghouse", "initial_lexicon")
    repo.add_vocabulary_term("swift", "initial_lexicon")

    logger.info("Demo data successfully seeded with calibrated repeat contact frequencies!")
