from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from card import Card

@dataclass
class ProcessResult:
    """Class for command processing results with confidence and feedback."""
    action: str
    card: Optional[Card] = None
    confidence: float = 1.0
    feedback: Optional[str] = None
    alternative_actions: List[Dict[str, Any]] = None
    
    def __post_init__(self):
        """Initialize list if needed."""
        if self.alternative_actions is None:
            self.alternative_actions = []