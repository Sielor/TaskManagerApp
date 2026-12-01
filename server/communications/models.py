from pydantic import BaseModel
from typing import Optional


# --- Card ---
class CardCreate(BaseModel):
    title: str
    description: str = ""
    due_date: Optional[str] = None
    category: Optional[str] = None
    assigned_to: Optional[str] = None


class CardUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None
    assigned_to: Optional[str] = None
    category: Optional[str] = None


class Card(BaseModel):
    title: str
    description: str
    due_date: str
    created_at: str
    updated_at: str
    assigned_to: str
    board_id: int
    category: str


# --- Board ---
class BoardCreate(BaseModel):
    title: str


class BoardRename(BaseModel):
    title: str


class Board(BaseModel):
    id: int
    title: str
    owner: str
    cards: list[Card] = []
    categories: list[str] = []


# --- Category ---
class CategoryCreate(BaseModel):
    title: str


class CategoryRename(BaseModel):
    title: str


# --- Auth ---
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    username: str
