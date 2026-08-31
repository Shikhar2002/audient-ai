import logging
from src.domain.ports.repository_port import CallRepository

logger = logging.getLogger('callradar.feedback')

class FeedbackLoop:
    def __init__(self, repo: CallRepository):
        self.repo = repo
    
    def submit_correction(
        self,
        call_id: str,
        field: str,
        old_value: str,
        new_value: str,
        corrected_by: str = 'manager'
    ) -> None:
        """Record a manager correction for self-learning."""
        self.repo.save_feedback(call_id, field, old_value, new_value, corrected_by)
        
        # If STT correction, add to vocabulary
        if field == 'transcription':
            words = new_value.split()
            for word in words:
                if len(word) > 2:
                    self.repo.add_vocabulary_term(word, f'correction:{call_id}')
        
        logger.info(f'Feedback recorded for call {call_id}: {field}')
    
    def get_accuracy_stats(self) -> dict:
        """Get system accuracy metrics for dashboard."""
        return self.repo.get_accuracy_stats()
    
    def get_vocabulary(self) -> list:
        """Get custom vocabulary terms for Whisper prompt."""
        return self.repo.get_custom_vocabulary()
