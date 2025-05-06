import sqlite3
import os
from typing import Optional
from card import Card

class DatabaseHandler:

    def __init__(self):
        self.clients = sqlite3.connect(os.getcwd() + "//server//database//clients.db")
        self.cards = sqlite3.connect(os.getcwd() + "//server//database//cards.db")

    
    def execute_action(action:str, db:str, card:Optional[Card]):
        """gets an action and database to execute the action on the database\n
        Action available are: create, delete, edit"""