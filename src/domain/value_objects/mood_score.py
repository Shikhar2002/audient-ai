class MoodScore:
    """Validated mood score between -2 (very negative) and +2 (very positive)."""
    __slots__ = ('_value',)
    
    def __init__(self, value: int):
        if not isinstance(value, int) or not -2 <= value <= 2:
            raise ValueError(f'MoodScore must be int in [-2, +2], got {value}')
        self._value = value
    
    @property
    def value(self) -> int:
        return self._value
    
    @property
    def label(self) -> str:
        labels = {-2: 'very_negative', -1: 'negative', 0: 'neutral', 1: 'positive', 2: 'very_positive'}
        return labels[self._value]
    
    def __repr__(self) -> str:
        return f'MoodScore({self._value})'
    
    def __eq__(self, other) -> bool:
        if isinstance(other, MoodScore):
            return self._value == other._value
        return NotImplemented
    
    def __int__(self) -> int:
        return self._value
