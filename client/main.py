import os
import subprocess
import tkinter as tk
from app.taskManagementApp import TaskManagementApp
from app.server import Client_server
from datetime import datetime
import logging
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    path = str(os.getcwd()).replace("\dist", '')
    os.system(f"pip3 install -r {path}//requirements.txt")
    logging.basicConfig(filename=path + f"//logs//clientlog {datetime.now().date()} {datetime.now().hour}.log", level=logging.INFO)
    logger.info(f"{datetime.now()} Client Initializing")
    root = tk.Tk()
    s = Client_server("0.0.0.0", 8734)
    app = TaskManagementApp(root, s)
    root.mainloop()