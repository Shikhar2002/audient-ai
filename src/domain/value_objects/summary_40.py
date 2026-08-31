class Summary40:
    """Value object enforcing ≤40 word summary. Hard truncation at construction."""
    MAX_WORDS = 40
    __slots__ = ('_text',)
    
    def __init__(self, text: str):
        words = text.strip().split()
        if len(words) > self.MAX_WORDS:
            self._text = ' '.join(words[:self.MAX_WORDS]) + '...'
        else:
            self._text = text.strip()
    
    @property
    def text(self) -> str:
        return self._text
    
    @property
    def word_count(self) -> int:
        return len(self._text.rstrip('...').split())
    
    def __str__(self) -> str:
        return self._text
    
    def __repr__(self) -> str:
        return f'Summary40({self._text!r})'
