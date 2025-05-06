from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from data.client import Client


@dataclass 
class Card:
    """Class for representing a task card."""
    title: str
    text: str
    card_id: Optional[int] = None
    people: Optional[Client]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Initialize dates if not provided."""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def update(self, title: Optional[str] = None, text: Optional[str] = None) -> None:
        """Update card fields and timestamp."""
        if title is not None:
            self.title = title
        if text is not None:
            self.text = text
        self.updated_at = datetime.now()