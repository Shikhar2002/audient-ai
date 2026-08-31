import unittest
from src.domain.entities.analysis import CallAnalysis, CallMetrics, MoodPoint
from src.application.score_attention import calculate_attention_score

class TestAttentionScorer(unittest.TestCase):
    def test_attention_scorer_unresolved_and_mood_drop(self):
        metrics = CallMetrics(
            talk_time_ratio=1.2,
            longest_silence_ms=10000,
            interruption_count=1,
            repeat_question_count=0,
            total_duration_ms=180000
        )
        
        analysis = CallAnalysis(
            call_id="call_test_1",
            resolved=False,
            mood_timeline=[
                MoodPoint(turn_index=0, speaker="customer", mood_value=0, timestamp_ms=0),
                MoodPoint(turn_index=1, speaker="agent", mood_value=0, timestamp_ms=5000),
                MoodPoint(turn_index=2, speaker="customer", mood_value=-2, timestamp_ms=10000, is_shift_point=True)
            ],
            mood_shift_turn_index=2
        )
        
        score = calculate_attention_score(metrics, analysis)
        self.assertGreaterEqual(score.score, 60)
        self.assertIn("unresolved_issue", score.breakdown)
        self.assertEqual(score.breakdown["unresolved_issue"], 35)
        self.assertEqual(score.breakdown["negative_mood_shift"], 25)

    def test_attention_scorer_empathy_gap(self):
        metrics = CallMetrics(
            talk_time_ratio=1.0,
            longest_silence_ms=5000,
            interruption_count=0,
            repeat_question_count=0,
            total_duration_ms=120000
        )
        
        analysis = CallAnalysis(
            call_id="call_test_2",
            resolved=True,
            mood_timeline=[
                MoodPoint(turn_index=0, speaker="customer", mood_value=-2, timestamp_ms=0),
                MoodPoint(turn_index=1, speaker="agent", mood_value=1, timestamp_ms=5000)
            ]
        )
        
        score = calculate_attention_score(metrics, analysis)
        self.assertEqual(score.breakdown.get("empathy_gap", 0), 10)

if __name__ == '__main__':
    unittest.main()
