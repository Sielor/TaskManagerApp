from dataclasses import dataclass
from typing import Optional


@dataclass 
class Client:
    """Class for representing a task card."""
    first_name: str
    last_name: str
    user_name: str
    password: str
    
    def update(self, user_name:str) -> None:
        """Update card fields and timestamp."""
        self.user_name = user_name