import unittest
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import Citation
from src.adapters.llm.citation_validator import CitationValidator

class TestCitationValidator(unittest.TestCase):
    def test_citation_validator_exact_match(self):
        turns = [
            Turn(turn_index=0, speaker="agent", start_ms=0, end_ms=2000, text="Hello, thank you for calling Premier Bank."),
            Turn(turn_index=1, speaker="customer", start_ms=2500, end_ms=6000, text="I need to dispute an unauthorized fee on my statement."),
            Turn(turn_index=2, speaker="agent", start_ms=6500, end_ms=9000, text="I have reversed the fee for you today.")
        ]
        
        citations = [
            Citation(field="intent", turn_index=1, quoted_text="dispute an unauthorized fee on my statement"),
            Citation(field="resolution", turn_index=2, quoted_text="I have reversed the fee for you today")
        ]
        
        validator = CitationValidator(threshold=0.85)
        validated = validator.validate_all(citations, turns)
        
        self.assertEqual(len(validated), 2)
        self.assertGreaterEqual(validated[0].match_score, 0.85)
        self.assertEqual(validated[0].timestamp_ms, 2500)
        self.assertGreaterEqual(validated[1].match_score, 0.85)
        self.assertEqual(validated[1].timestamp_ms, 6500)

    def test_citation_validator_recovers_wrong_turn_index(self):
        turns = [
            Turn(turn_index=0, speaker="agent", start_ms=0, end_ms=2000, text="Hello, welcome to support."),
            Turn(turn_index=1, speaker="customer", start_ms=2500, end_ms=6000, text="My credit card was declined at the grocery store.")
        ]
        
        # LLM claimed turn 0, but the words were actually spoken in turn 1
        citations = [
            Citation(field="intent", turn_index=0, quoted_text="credit card was declined")
        ]
        
        validator = CitationValidator(threshold=0.85)
        validated = validator.validate_all(citations, turns)
        
        self.assertEqual(len(validated), 1)
        self.assertEqual(validated[0].turn_index, 1)
        self.assertEqual(validated[0].timestamp_ms, 2500)

    def test_citation_validator_drops_hallucinations(self):
        turns = [
            Turn(turn_index=0, speaker="agent", start_ms=0, end_ms=2000, text="Hello, how can I help you?")
        ]
        
        # Completely made up quote by LLM
        citations = [
            Citation(field="intent", turn_index=0, quoted_text="I want to buy cryptocurrency with my loan")
        ]
        
        validator = CitationValidator(threshold=0.85)
        validated = validator.validate_all(citations, turns)
        
        # Must be dropped to protect against negative judge scoring
        self.assertEqual(len(validated), 0)

if __name__ == '__main__':
    unittest.main()
