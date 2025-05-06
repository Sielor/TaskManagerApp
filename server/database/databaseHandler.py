from datetime import datetime
import sqlite3
import os
from typing import Optional

class DatabaseHandler:

    def __init__(self, init = False):
        self.db = sqlite3.connect(os.getcwd() + "//server//database//database.db")
        self.cursor = self.db.cursor()

        if init is True:
            self.cursor.execute("CREATE TABLE clients (first_name TEXT, second_name TEXT, username TEXT, password TEXT)")
            self.cursor.execute("CREATE TABLE cards (title TEXT, text TEXT, board TEXT, owner TEXT, due_at TEXT, created_at TEXT, updated_at TEXT)")
            self.cursor.execute("CREATE TABLE boards (title TEXT, owner TEXT)")

    def get_user_boards(self, username:str) -> Optional[list]:
        res = self.cursor.execute(f"SELECT title FROM boards WHERE owner={username}").fetchall()
        return res

    def get_board_cards(self, board:str, username:str, created_at:datetime) -> Optional[list]:
        res = self.cursor.execute(f"SELECT title, text, due_at, created_at, updated_at FROM cards WHERE board={board} AND owner={username} AND created_at={created_at}").fetchall()
        return res