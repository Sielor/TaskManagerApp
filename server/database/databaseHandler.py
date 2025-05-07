from datetime import datetime
import sqlite3
import os
from typing import Optional
import logging
logger = logging.getLogger(__name__)

class DatabaseHandler:

    def __init__(self, init = False):
        """Initializes new DatabaseHandler
        
        The class is used to manipulate the following tables with simple functions

        TABLES:
            clients: (first_name, last_name, username, password)
            cards: (title, text, board_id, due_at, created_at, updated_at)
            boards: (id, title, owner, user, privilage)
        """
        self.db = sqlite3.connect(os.getcwd() + "//server//database//database.db")
        self.db.execute("PRAGMA foreign_keys = ON")
        self.cursor = self.db.cursor()

        if init is True:
            self.cursor.execute("CREATE TABLE clients (user TEXT PRIMARY KEY, first_name TEXT, last_name TEXT, password TEXT)")
            self.cursor.execute("CREATE TABLE cards (title TEXT, text TEXT, board_id TEXT, due_at TEXT, created_at TEXT, updated_at TEXT, user TEXT)")
            self.cursor.execute("CREATE TABLE boards (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, owner TEXT, FOREIGN KEY(owner) REFERENCES clients(user))")
            self.cursor.execute("CREATE TABLE privilages (user TEXT, privilage TEXT, board_id INTEGER, FOREIGN KEY(board_id) REFERENCES boards(id))")
        logger.info(f"[{datetime.now()}] Initialized DatabaseHandler")

    def get_board_id(self, username:str, title:str):
        """Gets the board ID from the table boards"""
        row = self.cursor.execute(f"SELECT board_id FROM privilages WHERE user={username} AND board_id IN (SELECT id FROM boards WHERE title={title})").fetchall()
        return row[0]['board_id']

    def get_user_boards(self, username:str) -> Optional[list]:
        """Returns the ID of the boards username is a part of"""
        rows = self.cursor.execute(f"SELECT id FROM boards WHERE user={username}").fetchall()
        return rows

    def get_board_cards(self, title:str, username:str) -> Optional[list]:
        """Returns the cards from a board"""
        board_id = self.get_board_id(username=username, title=title)
        rows = self.cursor.execute(f"SELECT title, text, due_at, created_at, updated_at FROM cards WHERE board_id={board_id} AND owner={username}").fetchall()
        return rows
    
    def validate_username_password(self, username:str, password:str) -> bool:
        """Function used to validate the password given
        Thus, never sending the password through the internet where its more vunerable"""
        logger.info(f"[{datetime.now()}] Validating Password...")
        row = self.cursor.execute(f"SELECT password FROM clients where username={username}").fetchall()
        if password == row[0]['password']:
            return True
        return False
    
    def delete_card(self, username:str, board_title:str, card_title:Optional[str] = None):
        """Deletes card
        
        if card not given deletes all the cards in the board"""
        board_id = self.get_board_id(username=username, title=board_title)
        if card_title is not None:
            self.cursor.execute(f"DELETE FROM cards WHERE title={card_title} AND username={username} AND board_id={board_id}")
        else:
            self.cursor.execute(f"DELETE FROM cards WHERE username={username} AND board_id={board_id}")
    
    def delete_board(self, title:str, username:str):
        """Deletes board and all its cards"""
        board_id = self.get_board_id(username=username, title=title)
        self.cursor.execute(f"DELETE FROM boards WHERE id={board_id} AND owner={username}")
        self.delete_card(username=username, board_id=board_id)

    def create_card(self, username:str, title:str, text:str, board_title:str, due_at:Optional[datetime] = None):
        """Creates new card"""
        board_id = self.get_board_id(username=username, title=board_title)
        if due_at is not None:
            self.cursor.execute(f"INSERT INTO cards VALUES ({title}, {text}, {board_id}, {due_at}, {datetime.now()}, {datetime.now()}")
        else:
            self.cursor.execute(f"INSERT INTO cards VALUES ({title}, {text}, {board_id}, NULL, {datetime.now()}, {datetime.now()}")
    
    def create_board(self, title:str, username:str):
        """Creates new board"""
        self.cursor.execute(f"INSERT INTO boards VALUES ({title}, {username}, {username}, admin)")

    def add_client_to_board(self, title:str, owner:str, username:str, privilage:str):
        """Adds client to board, which can be done only by the owner"""
        board_id = self.get_board_id(username=owner, title=title)
        if board_id is None:
            return
        self.cursor.execute(f"INSERT INTO privilages VALUES ({username}, {privilage}, {board_id})")

    def update_card(self, board_title:str, username:str, title:str, changeTitle:Optional[str] = None, changeText:Optional[str] = None, changeDueAt:Optional[datetime] = None, changeUser:Optional[str] = None) -> None:
        """Updates card based on information given"""
        board_id = self.get_board_id(username=username, title=board_title)
        isUpdated = False
        if changeText is not None:
            self.cursor.execute(f"UPDATE cards SET text={changeText} WHERE board_id={board_id} AND title={title}")
            isUpdated = True
        if changeDueAt is not None:
            self.cursor.execute(f"UPDATE cards SET due_at={changeDueAt} WHERE board_id={board_id} AND title={title}")
            isUpdated = True
        if changeUser is not None:
            self.cursor.execute(f"UPDATE cards SET user={changeUser} WHERE board_id={board_id} AND title={title}")
            isUpdated = True
        if changeTitle is not None:
            self.cursor.execute(f"UPDATE cards SET title={changeTitle} WHERE board_id={board_id} AND title={title}")
            title = changeTitle
            isUpdated = True
        if isUpdated == True:
            self.cursor.execute(f"UPDATE cards SET updated_at={datetime.now()} Where board_id={board_id} AND title={title}")

    def update_board_name(self, board_title:str, username:str, changeTitle:str):
        """Updates the boards title"""
        board_id = self.get_board_id(username=username, title=board_title)
        self.cursor.execute(f"UPDATE boards SET title={changeTitle} WHERE id={board_id}")