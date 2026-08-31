import unittest
from src.domain.value_objects.mood_score import MoodScore
from src.domain.value_objects.summary_40 import Summary40
from src.domain.value_objects.burnout_signal import BurnoutSignal

class TestMoodTracker(unittest.TestCase):
    def test_mood_score_validation(self):
        valid = MoodScore(2)
        self.assertEqual(valid.value, 2)
        self.assertEqual(valid.label, "very_positive")
        
        with self.assertRaises(ValueError):
            MoodScore(5)

    def test_summary_40_enforcement(self):
        long_text = "This is word " + " ".join([f"w{i}" for i in range(50)])
        summary = Summary40(long_text)
        self.assertLessEqual(summary.word_count, 40)
        self.assertTrue(summary.text.endswith("..."))

    def test_burnout_signal_risk_calculation(self):
        signal = BurnoutSignal(
            agent_id="agt_1",
            agent_name="Sarah",
            consecutive_high_risk_count=4,
            recent_attention_scores=[85, 70, 90, 65]
        )
        self.assertEqual(signal.risk_level, "watch")
        
        critical_signal = BurnoutSignal(
            agent_id="agt_2",
            agent_name="Bob",
            consecutive_high_risk_count=5,
            recent_attention_scores=[85, 80, 90, 75, 95]
        )
        self.assertEqual(critical_signal.risk_level, "critical")

if __name__ == '__main__':
    unittest.main()
