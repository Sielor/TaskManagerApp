from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import logging
logger = logging.getLogger(__name__)


@dataclass 
class Client:
    """Class for representing a task card."""
    first_name: str
    last_name: str
    user_name: str
    password: str

    def __post_init__(self):
        logger.info(f"[{datetime.now()}] New Client Created")
    
    def update(self, user_name:str) -> None:
        """Update card fields and timestamp."""
        logger.info(f"[{datetime.now()}] Client {self.user_name} changed to {user_name}")
        self.user_name = user_name