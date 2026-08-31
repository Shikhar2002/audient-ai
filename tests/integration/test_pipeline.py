import unittest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.infrastructure.database import Base
from src.adapters.persistence.sqlite_repository import SQLiteRepository
from src.domain.entities.call import Call
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import CallAnalysis, MoodPoint, Citation, CallMetrics

class TestPipelineIntegration(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        self.repo = SQLiteRepository(self.session)

    def tearDown(self):
        self.session.close()

    def test_full_call_persistence_and_retrieval(self):
        # 1. Save Call and participants
        self.repo.get_or_create_customer("cust_1", "Alice Walker")
        self.repo.get_or_create_agent("agt_1", "Bob Roberts")
        call = Call(
            id="call_101",
            customer_id="cust_1",
            agent_id="agt_1",
            audio_path="audio/call_101.mp3",
            content_hash="dummy_hash_101",
            pipeline_status="done"
        )
        self.repo.save_call(call)
        
        # 2. Save Turns
        turns = [
            Turn(turn_index=0, speaker="agent", start_ms=0, end_ms=2000, text="Hello Alice, how can I help you today?"),
            Turn(turn_index=1, speaker="customer", start_ms=2100, end_ms=4000, text="I want to unlock my debit card immediately.")
        ]
        self.repo.save_turns("call_101", turns)
        
        # 3. Save Analysis & Citations
        analysis = CallAnalysis(
            call_id="call_101",
            intent="Unlock debit card",
            issue_category="card_fraud_block",
            resolved=True,
            summary="Customer requested card unlock. Agent verified identity and unblocked card.",
            attention_score=15,
            mood_timeline=[
                MoodPoint(turn_index=0, speaker="agent", mood_value=1, timestamp_ms=0),
                MoodPoint(turn_index=1, speaker="customer", mood_value=0, timestamp_ms=2100)
            ],
            citations=[
                Citation(field="intent", turn_index=1, quoted_text="unlock my debit card", match_score=1.0, timestamp_ms=2100)
            ]
        )
        self.repo.save_analysis(analysis)
        self.repo.save_mood_points("call_101", analysis.mood_timeline)
        self.repo.save_citations("call_101", analysis.citations)
        
        # 4. Save Metrics
        metrics = CallMetrics(
            talk_time_ratio=1.0,
            longest_silence_ms=100,
            interruption_count=0,
            repeat_question_count=0,
            total_duration_ms=4000
        )
        self.repo.save_metrics("call_101", metrics)
        
        # Retrieve Call Detail (The Money View)
        detail = self.repo.get_call_detail("call_101")
        self.assertIsNotNone(detail)
        self.assertEqual(detail["customer_name"], "Alice Walker")
        self.assertEqual(detail["agent_name"], "Bob Roberts")
        self.assertEqual(len(detail["turns"]), 2)
        self.assertEqual(len(detail["mood_timeline"]), 2)
        self.assertEqual(len(detail["analysis"]["citations"]), 1)
        self.assertEqual(detail["analysis"]["intent"], "Unlock debit card")

if __name__ == '__main__':
    unittest.main()
