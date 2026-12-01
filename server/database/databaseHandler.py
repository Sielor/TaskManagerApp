from datetime import datetime
import json
import sqlite3
import os
import threading
from typing import Optional
import logging
logger = logging.getLogger(__name__)
sqlite3.threadsafety = 3

class DatabaseHandler:

    def __init__(self, init:bool = False):
        """Initializes new DatabaseHandler
        
        The class is used to manipulate the following tables with simple functions

        TABLES:
            clients: (user, password)
            cards: (title, text, board_id, due_date, created_at, updated_at)
            boards: (id, title, owner)
            privilages: (user, privilage, board_id)
        """
        self.db = sqlite3.connect(
            os.getcwd() + "//server//database//database.db",
            check_same_thread=False,
            )
        

        if init is True:
            self.cursor = self.db.cursor()
            self.cursor.execute("CREATE TABLE clients (user TEXT PRIMARY KEY, password TEXT)")
            self.cursor.execute("CREATE TABLE cards (title TEXT, description TEXT, due_date TEXT, created_at TEXT, updated_at TEXT, assigned_to TEXT, board_id Integer, category TEXT)")
            self.cursor.execute("CREATE TABLE boards (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, owner TEXT)")
            self.cursor.execute("CREATE TABLE privilages (user TEXT, privilage TEXT, board_id INTEGER)")
            self.cursor.execute("CREATE TABLE categories (board_id INTEGER, title TEXT)")
            self.cursor.close()
        logger.info(f"[{datetime.now()}] Initialized DatabaseHandler")

    def turn_data_to_json(self, rows, desc):
        columns = [col[0] for col in desc]
        data = [dict(zip(columns, row)) for row in rows]

        json_result = json.dumps(data)
        return json_result

    def get_board_id(self, username:str, title:str):
        self.cursor = self.db.cursor()
        """Gets the board ID from the table boards"""
        row = self.cursor.execute(f"SELECT * FROM privilages WHERE user={username} AND board_id IN (SELECT id FROM boards WHERE title={title})").fetchone()
        self.db.close()
        return row[0]

    def get_user_boards_id(self, username:str, to_json:bool = False) -> Optional[list]:
        """Returns the ID of the boards username is a part of"""
        self.cursor = self.db.cursor()
        cur = self.cursor.execute(f"SELECT * FROM privilages WHERE user='{username}'")
        rows = cur.fetchall()
        if rows != None:
            id_list = [row[2] for row in rows]
            if to_json:
                self.turn_data_to_json(rows=id_list, desc=cur.description)
            self.cursor.close()
            return id_list
        self.cursor.close()
        return None
    
    def get_user_boards(self, username:str, to_json:bool) -> Optional[list | str]:
        """Returns the boards that are assigned to the user"""
        id_list = self.get_user_boards_id(username=username)
        result = []
        if id_list:
            self.cursor = self.db.cursor()
            for id in id_list:
                cur = self.cursor.execute(f"SELECT * FROM boards WHERE id='{str(id)}'")
                board = cur.fetchone()
                if board is not None:
                    result.append(board)
            if to_json and result is not None:
                result = self.turn_data_to_json(rows=result, desc=cur.description)
            else:
                result = 'None'
            self.cursor.close()
            return result
        self.cursor.close()
        return None

    def get_board_cards(self, board_id: int, to_json: bool = False) -> Optional[list]:
        self.cursor = self.db.cursor()
        cur = self.cursor.execute(
            "SELECT * FROM cards WHERE board_id=?", (board_id,)
        )
        rows = cur.fetchall()
        cols = [desc[0] for desc in cur.description]
        self.cursor.close()

        if not rows:
            return []

        # Convert tuples → dicts
        result = [dict(zip(cols, row)) for row in rows]

        if to_json:
            return json.dumps(result)
        return result
    
    def get_user_cards(self, username:str) -> str:
        """Returns all cards assigned to boards user is part of"""
        id_list = self.get_user_boards_id(username=username)
        self.cursor = self.db.cursor()
        if len(tuple(id_list)) == 1:
            cur = self.cursor.execute(f"SELECT * FROM cards WHERE board_id == '{id_list[0]}'")
        else:
            cur = self.cursor.execute(f"SELECT * FROM cards WHERE board_id IN {str(tuple(id_list))}")
        rows = cur.fetchall()
        if rows == None:
            return ""
        rows = self.turn_data_to_json(rows=rows, desc=cur.description)
        self.cursor.close()
        if rows == "[]":
            return ""
        return rows
    
    def add_client(self, username:str, password:str) -> None:
        """Adds new client to the clients table"""
        self.cursor = self.db.cursor()
        self.cursor.execute(f"INSERT INTO clients(user, password) VALUES('{username}', '{password}')")
        self.cursor.close()
        self.db.commit()

    
    def validate_username_password(self, username:str, password:str) -> bool:
        """Function used to validate the password given"""
        self.cursor = self.db.cursor()
        try:
            row = self.cursor.execute(f"SELECT * FROM clients WHERE user='{username}'").fetchone()
            self.cursor.close()
            logger.info(row)
            if row:
                if password == row[1]:
                    return True
        except:
            self.cursor.close()
            return False
        self.cursor.close()
        return False
    
    def check_username_exists(self, username:str) -> bool:
        """Function checks if username exists already"""
        self.cursor = self.db.cursor()
        try:
            row = self.cursor.execute(f"SELECT * FROM clients WHERE user='{username}'").fetchone()
            self.cursor.close()
            if row[0] == username:
                return True
        except Exception as e:
            self.cursor.close()
            logger.info(repr(e))
        self.cursor.close()
        return False
    
    def delete_card(self, board_id:int, card_title:Optional[str] = None):
        """Deletes card
        if card not given deletes all the cards in the board"""
        self.cursor = self.db.cursor()
        if card_title is not None:
            self.cursor.execute(f"DELETE FROM cards WHERE title='{card_title}' AND board_id='{str(board_id)}'")
        else:
            self.cursor.execute(f"DELETE FROM cards WHERE board_id='{str(board_id)}'")
        self.cursor.close()
        self.db.commit()
    
    def delete_board(self, username:str, id:int):
        """Deletes board and all its cards"""
        self.cursor = self.db.cursor()
        self.cursor.execute(f"DELETE FROM boards WHERE id='{str(id)}' AND owner='{username}'")
        self.cursor.close()
        self.delete_card(board_id=id)

    def create_card(self, title:str, text:str, board_id:int, due_date:Optional[datetime] = None, username:str = None, category:str = None):
        """Creates new card
        returns if action was successful"""
        if not username:
            username = ""
        if due_date is None:
            due_date = ""
        if category is None:
            category = ""
        if self.check_board_exists(board_id=board_id):
            self.cursor = self.db.cursor()
            self.cursor.execute(f"INSERT INTO cards VALUES ('{title}', '{text}', '{due_date}', '{datetime.now().isoformat()}', '{datetime.now().isoformat()}', '{username}', '{str(board_id)}', '{category}')")
            self.cursor.close()
            self.db.commit()
            return True
        return False

    def check_board_exists(self, board_id:int) -> bool:
        """Checks if a board exists"""
        self.cursor = self.db.cursor()
        result = self.cursor.execute(f"SELECT id FROM boards WHERE id='{board_id}'").fetchone()
        self.cursor.close()
        if result is None or result == "[]":
            return False
        return True
    
    def create_board(self, title:str, username:str):
        """Creates new board"""
        self.cursor = self.db.cursor()
        id = self.cursor.execute(f"INSERT INTO boards(title, owner) VALUES ('{title}', '{username}') RETURNING *").fetchone()
        id = id[0]
        self.db.commit()
        self.cursor.execute(f"INSERT INTO privilages(user, privilage, board_id) VALUES ('{username}', 'owner', '{str(id)}')")
        self.cursor.close()
        self.db.commit()

        return id

    def add_client_to_board(self, board_id:int, username:str):
        """Adds client to board, which can be done only by the owner"""
        self.cursor = self.db.cursor()
        self.cursor.execute(f"INSERT INTO privilages VALUES ('{username}', 'editor', '{str(board_id)}')")
        self.cursor.close()
        self.db.commit()

    def remove_client_from_board(self, board_id:int, username:str):
        """Adds client to board, which can be done only by the owner"""
        self.cursor = self.db.cursor()
        self.cursor.execute(f"DELETE FROM privilages WHERE user='{username}' AND board_id='{str(board_id)}'")
        self.cursor.close()
        self.db.commit()

    def update_card(self, board_id:int, title:str, changeTitle:Optional[str] = None, changeText:Optional[str] = None, changeDueAt:Optional[datetime] = None, changeUser:Optional[str] = None, changeCategory:Optional[str] = None) -> None:
        """Update card"""
        self.cursor = self.db.cursor()
        if changeText: self.cursor.execute(f"UPDATE cards SET description='{changeText}' WHERE board_id='{str(board_id)}' AND title='{title}'")
        if changeDueAt: self.cursor.execute(f"UPDATE cards SET due_date='{changeDueAt}' WHERE board_id='{str(board_id)}' AND title='{title}'")
        if changeUser: self.cursor.execute(f"UPDATE cards SET assigned_to='{changeUser}' WHERE board_id='{str(board_id)}' AND title='{title}'")
        if changeCategory: self.cursor.execute(f"UPDATE cards SET category='{changeCategory}' WHERE board_id='{str(board_id)}' AND title='{title}'")
        if changeTitle: self.cursor.execute(f"UPDATE cards SET title='{changeTitle}' WHERE board_id='{str(board_id)}' AND title='{title}'")
        title = changeTitle
        self.cursor.execute(f"UPDATE cards SET updated_at='{datetime.now().isoformat()}' Where board_id='{str(board_id)}' AND title='{title}'")
        self.cursor.close()
        self.db.commit()

    def update_board_name(self, board_title:str, username:str, changeTitle:str):
        """Updates the boards title"""
        board_id = self.get_board_id(username=username, title=board_title)
        self.cursor = self.db.cursor()
        self.cursor.execute(f"UPDATE boards SET title='{changeTitle}' WHERE id='{str(board_id)}'")
        self.cursor.close()
        self.db.commit()

    def get_board_categories(self, username:str):
        """Gets all categories for user boards"""
        id_list = self.get_user_boards_id(username=username)
        result = ""
        if id_list:
            self.cursor = self.db.cursor()
            if len(tuple(id_list)) == 1:
                cur = self.cursor.execute(f"SELECT * FROM categories WHERE board_id == '{id_list[0]}'")
            else:
                cur = self.cursor.execute(f"SELECT * FROM categories WHERE board_id IN {str(tuple(id_list))}")
            categories = cur.fetchall()
            if categories == None:
                return ""
            categories = self.turn_data_to_json(rows=categories, desc=cur.description)
            if categories != "[]":
                result += categories + "\n"
            self.cursor.close()
            return result
        return ""

    def create_category(self, title:str, board_id:int):
        """Creates new category"""
        self.cursor = self.db.cursor()
        self.cursor.execute(f"INSERT INTO categories(board_id, title) VALUES('{board_id}', '{title}')")
        self.cursor.close()
        self.db.commit()

    def update_category(self, title:str, board_id:int, changeTitle:str):
        """Update category"""
        self.cursor = self.db.cursor()
        self.cursor.execute(f"UPDATE categories SET title='{changeTitle}' WHERE board_id='{str(board_id)}' AND title='{title}'")
        self.cursor.execute(f"UPDATE cards SET category='{changeTitle}' WHERE board_id='{str(board_id)}' AND category='{title}'")
        self.cursor.close()
        self.db.commit()

    def delete_category(self, title:str, board_id:int):
        """Delete category"""
        self.cursor = self.db.cursor()
        self.cursor.execute(f"DELETE FROM categories WHERE title='{title}' AND board_id='{str(board_id)}'")
        self.cursor.execute(f"UPDATE cards SET category='' WHERE category='{title}' AND board_id={board_id}")
        self.cursor.close()
        self.db.commit()

    def get_board_users(self, board_id:int):
        """Return list of all users in board"""
        results = []
        self.cursor = self.db.cursor()
        users = self.cursor.execute(f"SELECT user FROM privilages WHERE board_id='{str(board_id)}'").fetchall()
        for u in users:
            results.append(u[0])
        results = json.dumps(results)
        logger.info(results)
        self.cursor.close()
        return results
