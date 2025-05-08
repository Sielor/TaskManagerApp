import tkinter as tk
from app.taskManagementApp import TaskManagementApp
from app.server import Client_server

if __name__ == "__main__":
    root = tk.Tk()
    s = Client_server("127.0.0.1", 8734)
    app = TaskManagementApp(root, s)
    root.mainloop()