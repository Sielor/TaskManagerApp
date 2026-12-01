import json
import logging
from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware

from communications.models import (
    Board, BoardCreate, BoardRename,
    Card, CardCreate, CardUpdate,
    CategoryCreate, CategoryRename,
    LoginRequest, LoginResponse,
)

from database.databaseHandler import DatabaseHandler

logger = logging.getLogger(__name__)

# ─── Single DB instance ───
db = DatabaseHandler()

# ─── Simple in-memory session (username -> authenticated) ───
_sessions: set[str] = set()


def get_current_user(x_username: str = Header(...)) -> str:
    """Validate that the user is authenticated."""
    if x_username not in _sessions:
        raise HTTPException(401, "Not authenticated")
    return x_username


router = APIRouter()


# ─── Auth ───
@router.post("/auth/login", response_model=LoginResponse)
def login(body: LoginRequest):
    if not db.validate_username_password(body.username, body.password):
        return LoginResponse(success=False, username="")
    _sessions.add(body.username)
    return LoginResponse(success=True, username=body.username)


@router.post("/auth/logout")
def logout(user: str = Depends(get_current_user)):
    _sessions.discard(user)


# ─── Boards ───
@router.get("/boards", response_model=list[Board])
def list_boards(user: str = Depends(get_current_user)):
    board_ids = db.get_user_boards_id(username=user)
    if not board_ids:
        return []

    result = []
    for bid in board_ids:
        boards_json = db.get_user_boards(username=user, to_json=True)
        # get_user_boards returns all boards for user; filter by id
        if isinstance(boards_json, str) and boards_json != "None":
            all_boards = json.loads(boards_json)
            for b in all_boards:
                if b["id"] == bid:
                    # Fetch cards and categories
                    cards = db.get_board_cards(board_id=bid)
                    if isinstance(cards, str) and cards:
                        cards = json.loads(cards)
                    elif not isinstance(cards, list):
                        cards = []

                    cats = db.get_board_categories(username=user)
                    cat_list = []
                    if isinstance(cats, str) and cats:
                        for line in cats.strip().split("\n"):
                            if line.strip():
                                parsed = json.loads(line)
                                for c in parsed:
                                    if c["board_id"] == bid:
                                        cat_list.append(c["title"])

                    result.append(Board(
                        id=b["id"],
                        title=b["title"],
                        owner=b["owner"],
                        cards=[Card(**c) for c in cards],
                        categories=cat_list,
                    ))
                    break
    return result


@router.post("/boards", response_model=Board, status_code=201)
def create_board(body: BoardCreate, user: str = Depends(get_current_user)):
    board_id = db.create_board(title=body.title, username=user)
    return Board(id=board_id, title=body.title, owner=user, cards=[], categories=[])


@router.patch("/boards/{board_id}", response_model=Board)
def rename_board(board_id: int, body: BoardRename, user: str = Depends(get_current_user)):
    board = _get_board(board_id)
    db.update_board_name(board_title=board["title"], username=user, changeTitle=body.title)
    board["title"] = body.title
    return _board_with_data(board, user)


@router.delete("/boards/{board_id}", status_code=204)
def delete_board(board_id: int, user: str = Depends(get_current_user)):
    board = _get_board(board_id)
    if board["owner"] != user:
        raise HTTPException(403, "Not board owner")
    db.delete_board(username=user, id=board_id)


# ─── Categories ───
@router.post("/boards/{board_id}/categories", status_code=201)
def add_category(board_id: int, body: CategoryCreate, user: str = Depends(get_current_user)):
    db.create_category(title=body.title, board_id=board_id)
    board = _get_board(board_id)
    return _board_with_data(board, user)

@router.delete("/boards/{board_id}/categories/{title}", status_code=204)
def delete_category(board_id: int, title: str, user: str = Depends(get_current_user)):
    db.delete_category(title=title, board_id=board_id)

@router.patch("/boards/{board_id}/categories/{title}")
def rename_category(board_id: int, title: str, body: CategoryRename, user: str = Depends(get_current_user)):
    db.update_category(title=title, board_id=board_id, changeTitle=body.title)
    board = _get_board(board_id)
    return _board_with_data(board, user)   


# ─── Cards ───
@router.post("/boards/{board_id}/cards", response_model=Card, status_code=201)
def create_card(board_id: int, body: CardCreate, user: str = Depends(get_current_user)):
    success = db.create_card(
        title=body.title,
        text=body.description,
        board_id=board_id,
        due_date=body.due_date,
        username=user,
        category=body.category,
    )
    if not success:
        raise HTTPException(404, "Board not found")
    # Fetch the created card
    cards = db.get_board_cards(board_id=board_id)
    if isinstance(cards, str) and cards:
        cards = json.loads(cards)
    for c in cards:
        if c["title"] == body.title:
            return Card(**c)
    raise HTTPException(500, "Card not found after insert")


@router.patch("/boards/{board_id}/cards/{title}", response_model=Card)
def update_card(board_id: int, title: str, body: CardUpdate, user: str = Depends(get_current_user)):
    db.update_card(
        board_id=board_id,
        title=title,
        changeTitle=body.title,
        changeText=body.description,
        changeDueAt=body.due_date,
        changeUser=body.assigned_to,
        changeCategory=body.category,
    )
    # Fetch updated card
    cards = db.get_board_cards(board_id=board_id)
    if isinstance(cards, str) and cards:
        cards = json.loads(cards)
    new_title = body.title or title
    for c in cards:
        if c["title"] == new_title:
            return Card(**c)
    raise HTTPException(404, "Card not found")


@router.delete("/boards/{board_id}/cards/{title}", status_code=204)
def delete_card(board_id: int, title: str, user: str = Depends(get_current_user)):
    db.delete_card(board_id=board_id, card_title=title)


# ─── Helpers ───
def _get_board(board_id: int) -> dict:
    boards_json = db.get_user_boards(username="", to_json=True)
    # Fallback: query directly
    import sqlite3, os
    conn = sqlite3.connect(os.getcwd() + "//server//database//database.db")
    cur = conn.cursor()
    row = cur.execute("SELECT id, title, owner FROM boards WHERE id=?", (board_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "Board not found")
    return {"id": row[0], "title": row[1], "owner": row[2]}


def _board_with_data(board: dict, user: str) -> Board:
    bid = board["id"]
    cards = db.get_board_cards(board_id=bid)
    if isinstance(cards, str) and cards:
        cards = json.loads(cards)
    elif not isinstance(cards, list):
        cards = []

    cats = db.get_board_categories(username=user)
    cat_list = []
    if isinstance(cats, str) and cats:
        for line in cats.strip().split("\n"):
            if line.strip():
                parsed = json.loads(line)
                for c in parsed:
                    if c["board_id"] == bid:
                        cat_list.append(c["title"])

    return Board(
        id=board["id"],
        title=board["title"],
        owner=board["owner"],
        cards=[Card(**c) for c in cards],
        categories=cat_list,
    )

@router.post("/auth/register", status_code=201)
def register(body: LoginRequest):
    if db.check_username_exists(body.username):
        raise HTTPException(409, "Username already exists")
    db.add_client(username=body.username, password=body.password)
    return {"success": True}

# ─── App ───
app = FastAPI(title="Board API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix="/api")
