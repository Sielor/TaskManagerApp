from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from data.client import Client
import logging
logger = logging.getLogger(__name__)

@dataclass 
class Card:
    """Class for representing a task card."""
    title: str = "Untitled Card"
    text: str = "No Text"
    people: Optional[Client] = None
    due_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Initialize dates if not provided."""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
        logger.info(f"[{datetime.now()}] New Card Created")
    
    def update(self, title: Optional[str] = None, text: Optional[str] = None, due_at: Optional[datetime] = None) -> None:
        """Update card fields and timestamp."""
        if title is not None:
            self.title = title
        if text is not None:
            self.text = text
        if due_at is not None:
            self.due_at = due_at
        self.updated_at = datetime.now()
        logger.info(f"[{datetime.now()}] Card {title} Updated")