import re
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import datetime
import json
from tkcalendar import DateEntry
import os
from PIL import Image, ImageTk
from app.server import Client_server
from tools.ThreadWithReturnValue import ThreadWithReturnValue
from tools.StoppableThread import StoppableThread
import logging
logger = logging.getLogger(__name__)

class TaskManagementApp:
    def __init__(self, root:tk.Tk, server:Client_server):
        self.root = root
        root.iconbitmap(os.getcwd() + "//app//resources//gear-16.ico")
        self.root.title("Productivio")
        self.root.geometry("1920x1080")
        self.root.minsize(1000, 600)
        self.server = server
        self.current_location = ""
        self.pattern = r'[^a-zA-Z0-9]'
        
        # Variables
        self.current_user = None
        self.current_board = None
        self.boards = []
        self.categories = []
        self.tasks = []
        self.users = []
        
        # Theme settings
        self.bg_color = "#262626"
        self.accent_color = "#cf7208"
        self.text_color = "#d9620d"
        self.highlight_color = "#d9620d"
        
        # Apply theme
        self.root.configure(bg=self.bg_color)
        self.style = ttk.Style(root)
        self.style.theme_use("clam")
        
        # Configure styles
        self.style.configure("TFrame", background=self.bg_color)
        self.style.configure("TLabel", background=self.bg_color, foreground=self.text_color)
        self.style.configure("TButton", background=self.accent_color, foreground="Black")
        self.style.map("TButton", 
                      background=[("active", self.highlight_color), ("disabled", "#262626")])
        
        # Main container
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        #Try to connect to server
        attempt = self.server.connect()
        if attempt is not None:
            self.show_network_connection_error_page()
        else:
            # Show login page
            self.show_login_page()

    def show_network_connection_error_page(self):
        self.current_location = "network"
        self.clear_main_container()
        connection_frame = ttk.Frame(self.main_container, padding=50)
        connection_frame.pack(expand=True)

        #Error Text
        error_lable = ttk.Label(connection_frame, text="Network Connection Lost\nClick To Retry", font=("Roboto Condensed", 36, "bold"), background=self.bg_color)
        error_lable.grid(row=0, column=0, columnspan=2, pady=(0,30))

        #Retry connection button
        retry_btn = ttk.Button(connection_frame, text="Retry", command=self.handle_retry)
        retry_btn.grid(row=2, column=0, columnspan=2, pady=10)

    # ===== Authentication Views =====
    def show_login_page(self):
        self.clear_main_container()
        self.current_location = "login"
        
        # Login frame
        login_frame = ttk.Frame(self.main_container, padding=50)
        login_frame.pack(expand=True)
        
        # App logo/title
        title_label = ttk.Label(login_frame, text="Productivi", font=("Roboto Condensed", 24, "bold"), background=self.bg_color)
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 30))

        logo = ImageTk.PhotoImage(Image.open(os.getcwd() + "//app/resources//gear-32.png"))
        logo_lable = ttk.Label(login_frame, image=logo, background=self.bg_color)
        logo_lable.grid(row=0, column=1, padx=(115, 0), pady=(0, 32))
        logo_lable.image = logo
        
        # Username
        ttk.Label(login_frame, text="Username:", font=("Roboto Condensed", 12), background=self.bg_color).grid(row=1, column=0, sticky="w", pady=(0, 10))
        self.username_entry = ttk.Entry(login_frame, width=30, font=("Roboto Condensed", 12), background=self.bg_color)
        self.username_entry.grid(row=1, column=1, pady=(0, 10), padx=10)
        
        # Password
        ttk.Label(login_frame, text="Password:", font=("Roboto Condensed", 12), background=self.bg_color).grid(row=2, column=0, sticky="w", pady=(0, 20))
        self.password_entry = ttk.Entry(login_frame, width=30, font=("Roboto Condensed", 12), show="•", background=self.bg_color)
        self.password_entry.grid(row=2, column=1, pady=(0, 20), padx=10)
        
        # Login button
        login_btn = ttk.Button(login_frame, text="Sign In", command=self.handle_login)
        login_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Register link
        register_frame = ttk.Frame(login_frame)
        register_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Label(register_frame, text="Don't have an account? ", font=("Roboto Condensed", 10), background=self.bg_color).pack(side=tk.LEFT)
        register_link = ttk.Label(register_frame, text="Sign Up", font=("Roboto Condensed", 10), foreground=self.accent_color, cursor="hand2", background=self.bg_color)
        register_link.pack(side=tk.LEFT)
        register_link.bind("<Button-1>", lambda e: self.show_register_page())
        
    def show_register_page(self):
        self.clear_main_container()
        self.current_location = "register"
        
        # Register frame
        register_frame = ttk.Frame(self.main_container, padding=50)
        register_frame.pack(expand=True)
        
        # App logo/title
        title_label = ttk.Label(register_frame, text="Create Account", font=("Roboto Condensed", 24, "bold"), background=self.bg_color)
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 30))
        
        # Username
        ttk.Label(register_frame, text="Username:", font=("Roboto Condensed", 12), background=self.bg_color).grid(row=1, column=0, sticky="w", pady=(0, 10))
        self.reg_username_entry = ttk.Entry(register_frame, width=30, font=("Roboto Condensed", 12), background=self.bg_color)
        self.reg_username_entry.grid(row=1, column=1, pady=(0, 10), padx=10)
        
        # Password
        ttk.Label(register_frame, text="Password:", font=("Roboto Condensed", 12), background=self.bg_color).grid(row=2, column=0, sticky="w", pady=(0, 10))
        self.reg_password_entry = ttk.Entry(register_frame, width=30, font=("Roboto Condensed", 12), show="•", background=self.bg_color)
        self.reg_password_entry.grid(row=2, column=1, pady=(0, 10), padx=10)
        
        # Confirm Password
        ttk.Label(register_frame, text="Confirm Password:", font=("Roboto Condensed", 12)).grid(row=3, column=0, sticky="w", pady=(0, 20))
        self.reg_confirm_entry = ttk.Entry(register_frame, width=30, font=("Roboto Condensed", 12), show="•")
        self.reg_confirm_entry.grid(row=3, column=1, pady=(0, 20), padx=10)
        
        # Register button
        register_btn = ttk.Button(register_frame, text="Sign Up", command=self.handle_register)
        register_btn.grid(row=5, column=0, columnspan=2, pady=10)
        
        # Login link
        login_frame = ttk.Frame(register_frame)
        login_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Label(login_frame, text="Already have an account? ", font=("Roboto Condensed", 10)).pack(side=tk.LEFT)
        login_link = ttk.Label(login_frame, text="Sign In", font=("Roboto Condensed", 10), foreground=self.accent_color, cursor="hand2")
        login_link.pack(side=tk.LEFT)
        login_link.bind("<Button-1>", lambda e: self.show_login_page())

    def handle_retry(self):
        t = ThreadWithReturnValue(target=self.server.connect)
        t.start()
        attempt = t.join()
        if attempt is None:
            self.show_login_page()

    def handle_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        if re.search(self.pattern, username) or re.search(self.pattern, password):
            messagebox.showerror("Error", "The allowed characters are the alphabet and numerals")
            return
        
        t = ThreadWithReturnValue(target=self.handle_login_network, args=(username, password,))
        logger.info("Attempting login")
        t.start()
        result = t.join()
        if result == 1:
            self.updater = StoppableThread(target=self.keep_updated)
            self.updater.daemon = True
            self.updater.start()
            self.show_boards_page()
        elif result == 2:
            messagebox.showerror("Error", "One of the fields is incorrect")
        elif result == 3:
            messagebox.showerror("Error", "Couldn't Retrieve Data")
        elif result == 4:
            self.show_network_connection_error_page()
            messagebox.showerror("Error", "Please Try Again")

    def handle_login_network(self, username, password):
        try:
            data = self.server.send_data(f"IZI\n100\n{username}\n{password}")
            if data[0] == "IZI" and data[1] == "101":
                logger.info("login succesful!")
                self.current_user = username
                data = self.server.send_data(f"IZI\n200")
                if data[0] == "IZI" and data[1] == "201":
                    if data[2] != 'None' and data[2] != "[]":
                        self.boards = json.loads(data[2])
                        logger.info("loaded boards")
                        logger.info(self.boards[0])
                        if data[3] != "":
                            self.tasks = json.loads(data[3])
                            logger.info("loaded tasks")
                        if data[4] != "":
                            self.categories = json.loads(data[4])
                            logger.info("loaded catgories")
                    return 1
                else:
                    return 3
            elif data[0] == "IZI" and data[1] == "103":
                return 2
        except Exception as e:
            return 4
        
    def keep_updated(self):
        while True:
            update_board = False
            update_card = False
            time.sleep(20)
            data = self.server.send_data(f"IZI\n200\n")
            if data[0] == "IZI" and data[1] == "201":
                    if data[2] != 'None' and data[2] != "[]" and data[2] != "":
                        if self.boards != json.loads(data[2]):
                            self.boards = json.loads(data[2])
                            update_board = True
                        logger.info("loaded boards")
                        logger.info(self.boards[0])
                        if "" != data[3]:
                            if self.tasks != json.loads(data[3]):
                                self.tasks = json.loads(data[3])
                                update_card = True
                            logger.info("loaded tasks")
                        if "" != data[4]:
                            if self.categories != json.loads(data[4]):
                                self.categories = json.loads(data[4])
                                update_card = True
                            logger.info("loaded catgories")
            if self.current_location == "boards" and update_board:
                self.show_boards_page()
            elif self.current_location == "tasks" and update_card:
                self.display_tasks()
            

    def handle_register(self):
        username = self.reg_username_entry.get()
        password = self.reg_password_entry.get()
        confirm = self.reg_confirm_entry.get()

        if not username or not password or not confirm:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        elif re.search(self.pattern, username) or re.search(self.pattern, password):
            messagebox.showerror("Error", "The allowed characters are the alphabet and numerals")
            return
            
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        t = ThreadWithReturnValue(target=self.handle_register_network, args=(username, password,))
        t.start()
        result = t.join()
        match result:
            case 1:
                messagebox.showinfo("Success", "Registration successful! Please log in.")
                self.show_login_page()
            case 2:
                messagebox.showerror("Error", "Username Already Exists!")
            case 3:
                messagebox.showerror("Error", "Something went wrong... Try again")
            case 4:
                messagebox.showerror("Error", "Connection Disconnected!")
                self.show_network_connection_error_page()


    def handle_register_network(self, username, password):
        try:
            data = self.server.send_data(f"IZI\n150\n{username}")
            if data[0] == "IZI" and data[1] == "151":
                data = self.server.send_data(f"IZI\n160\n{password}")
                if data[0] == "IZI" and data[1] == "161":
                    return 1
                else:
                    return 3
            elif data[0] == "IZI" and data[1] == "153":
                return 2
        except Exception as e:
            return 4


    # ===== Board Views =====
    def show_boards_page(self):
        self.clear_main_container()
        self.current_location = "boards"
        
        # Create main layout
        self.create_app_header()
        
        # Content area
        content_frame = ttk.Frame(self.main_container)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Boards header
        header_frame = ttk.Frame(content_frame)
        header_frame.pack(fill=tk.X, pady=(20, 15))
        
        ttk.Label(header_frame, text="My Boards", font=("Roboto Condensed", 18, "bold"), background=self.bg_color).pack(side=tk.LEFT)
        
        new_board_btn = ttk.Button(header_frame, text="+ New Board", command=self.create_new_board)
        new_board_btn.pack(side=tk.RIGHT)

        # Boards grid
        boards_frame = ttk.Frame(content_frame)
        boards_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a canvas with scrollbar for the boards
        canvas = tk.Canvas(boards_frame, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(boards_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Grid layout for board cards
        row, col = 0, 0
        max_cols = 3
        
        if not self.boards:
            no_boards_label = ttk.Label(scrollable_frame, text="No boards yet. Create your first board!", font=("Roboto Condensed", 12))
            no_boards_label.grid(row=0, column=0, padx=10, pady=10)
        
        else:
            for board in self.boards:
                board_card = self.create_board_card(scrollable_frame, board)
                board_card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
                
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1
                    
            # Configure grid weights
            for i in range(max_cols):
                scrollable_frame.columnconfigure(i, weight=1)

    def create_board_card(self, parent, board):
        # Card frame
        card = ttk.Frame(parent, borderwidth=1, relief="solid", padding=10)
        card.configure(style="Card.TFrame")
        self.style.configure("Card.TFrame", background=self.bg_color, bordercolor="#dddddd")
        
        # Board title
        title = ttk.Label(card, text=board["title"], font=("Roboto Condensed", 16, "bold"), background=self.bg_color, wraplength=200)
        title.pack(anchor="w", padx=(0, 30), pady=(0, 30))
        self.style.configure("TLabel", background=self.bg_color)
        
        # Task count
        board_tasks = [t for t in self.tasks if t["board_id"] == board["id"]]
        task_count = ttk.Label(card, text=f"{len(board_tasks)} tasks", font=("Roboto Condensed", 10))
        task_count.pack(anchor="w", pady=(0, 15))
        
        # Open button
        open_btn = ttk.Button(card, text="Open Board", 
                           command=lambda b=board: self.open_board(b))
        open_btn.pack(fill=tk.X)

        # Delete button
        delete_btn = ttk.Button(card, text="Delete Board", command=lambda b=board: self.delete_board(b))
        delete_btn.pack(fill=tk.X, pady=(5, 0))
        
        # Make entire card clickable
        for widget in [card, title, task_count]:
            widget.bind("<Button-1>", lambda e, b=board: self.open_board(b))
            widget.bind("<Enter>", lambda e, w=card: self.on_card_hover(w, True))
            widget.bind("<Leave>", lambda e, w=card: self.on_card_hover(w, False))
        
        return card
        
    def on_card_hover(self, widget, hovering):
        if hovering:
            widget.configure(style="CardHover.TFrame")
            self.style.configure("CardHover.TFrame", background="#262525", bordercolor="#3498db")
        else:
            widget.configure(style="Card.TFrame")
            self.style.configure("Card.TFrame", background=self.bg_color, bordercolor="#dddddd")

    def delete_board(self, board):
        if messagebox.askyesno("Confirm Delete", f"Delete board '{board['title']}' and all its tasks and categories?"):
            self.tasks = [t for t in self.tasks if t["board_id"] != board["id"]]
            self.categories = [c for c in self.categories if c["board_id"] != board["id"]]
            self.boards = [b for b in self.boards if b["id"] != board["id"]]
            t = ThreadWithReturnValue(target=self.delete_board_network, args=(board,))
            t.start()
            t.join()
            self.show_boards_page()

    def delete_board_network(self, board):
        self.server.send_data(f"IZI\n212\n{board['id']}")

    def create_new_board(self):
        board_name = simpledialog.askstring("New Board", "Enter board title:")
        if board_name:
            id = self.create_new_board_network(board_name=board_name)

            new_board = {
                "id": id,
                "title": board_name,
                "user": self.current_user,
            }
            self.boards.append(new_board)
            self.show_boards_page()

    def create_new_board_network(self, board_name) -> int:
        logger.info("Sending request for new board")
        data = self.server.send_data(f"IZI\n210\n{board_name}")
        return data[2]

    def open_board(self, board):
        self.current_board = board
        t = ThreadWithReturnValue(target=self.open_board_network, args=(board,))
        t.start()
        t.join()
        self.show_tasks_page()

    def open_board_network(self, board):
        users = self.server.send_data("IZI\n202\n" + str(board["id"]))
        if users:
            self.users = json.loads(users[2])
        else:
            self.users = []

    # ===== Task Views =====
    def show_tasks_page(self):
        self.clear_main_container()
        self.current_location = "tasks"
        
        # Create main layout
        self.create_app_header()
        
        # Board header
        board_header = ttk.Frame(self.main_container)
        board_header.pack(fill=tk.X, padx=20, pady=(10, 0))
        
        # Back button
        back_btn = ttk.Button(board_header, text="← Back to Boards", 
                           command=self.show_boards_page)
        back_btn.pack(side=tk.LEFT, pady=10)
        
        # Board title
        board_title = ttk.Label(board_header, text=self.current_board["title"], 
                             font=("Roboto Condensed", 18, "bold"), background=self.bg_color)
        board_title.pack(side=tk.LEFT, padx=15)
        
        # Board actions
        actions_frame = ttk.Frame(board_header)
        actions_frame.pack(side=tk.RIGHT)
        
        add_task_btn = ttk.Button(actions_frame, text="+ Add Task", 
                                    command=self.show_add_task_dialog)
        add_task_btn.pack(side=tk.LEFT, padx=5)
        
        #Manage Categories
        manage_categories_btn = ttk.Button(actions_frame, text="Manage Categories", 
                                    command=self.show_categories_dialog)
        manage_categories_btn.pack(side=tk.LEFT, padx=5) 

        new_category_btn = ttk.Button(actions_frame, text="+ New Category", 
                                    command=self.show_add_category_dialog)
        new_category_btn.pack(side=tk.LEFT, padx=5)


        manage_user_btn = ttk.Button(actions_frame, text="Manage Users", 
                                    command=self.show_users_dialog)
        manage_user_btn.pack(side=tk.LEFT, padx=5) 

        add_user_btn = ttk.Button(actions_frame, text="+ Add User", 
                                    command=self.show_add_user_dialog)
        add_user_btn.pack(side=tk.LEFT, padx=5)

        # Filter/sort options
        filter_frame = ttk.Frame(self.main_container)
        filter_frame.pack(fill=tk.X, padx=20, pady=(10, 0))
        
        ttk.Label(filter_frame, text="Filter by:").pack(side=tk.LEFT, padx=(0, 10))
        
        # Category filter
        self.category_filter_var = tk.StringVar(value="All Categories")
        category_filter = ttk.Combobox(filter_frame, textvariable=self.category_filter_var, 
                                   values=["All Categories"] + [c["title"] for c in self.categories], background=self.bg_color)
        category_filter.pack(side=tk.LEFT, padx=(0, 20))
        category_filter.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Date filter
        self.date_filter_var = tk.StringVar(value="All Dates")
        date_filter = ttk.Combobox(filter_frame, textvariable=self.date_filter_var, 
                               values=["All Dates", "Today", "Tomorrow", "This Week", "Overdue"], background=self.bg_color)
        date_filter.pack(side=tk.LEFT)
        date_filter.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Sort
        ttk.Label(filter_frame, text="Sort by:").pack(side=tk.LEFT, padx=(20, 10))
        self.sort_var = tk.StringVar(value="Title")
        sort_combobox = ttk.Combobox(filter_frame, textvariable=self.sort_var, 
                                 values=["Title", "Category"], background=self.bg_color)
        sort_combobox.pack(side=tk.LEFT)
        sort_combobox.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Tasks container
        tasks_container = ttk.Frame(self.main_container)
        tasks_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # ===== AI Chat Widget =====
        chat_frame = ttk.Frame(self.main_container)
        chat_frame.place(relx=1.0, rely=1.0, anchor="se", x=-20, y=-20)  # bottom-right padding

        # Chat box container
        chat_container = ttk.Frame(chat_frame, width=300, height=300, relief="solid", borderwidth=1)
        chat_container.pack_propagate(False)
        chat_container.grid(row=0, column=0)

        # Chat display (scrollable)
        chat_display_canvas = tk.Canvas(chat_container, bg="white", height=250)
        chat_scrollbar = ttk.Scrollbar(chat_container, orient="vertical", command=chat_display_canvas.yview)
        chat_scrollable_frame = ttk.Frame(chat_display_canvas)

        chat_scrollable_frame.bind(
            "<Configure>",
            lambda e: chat_display_canvas.configure(scrollregion=chat_display_canvas.bbox("all"))
        )

        chat_display_canvas.create_window((0, 0), window=chat_scrollable_frame, anchor="nw")
        chat_display_canvas.configure(yscrollcommand=chat_scrollbar.set)

        chat_display_canvas.pack(side="left", fill="both", expand=True)
        chat_scrollbar.pack(side="right", fill="y")

        # Message input
        entry_frame = ttk.Frame(chat_frame)
        entry_frame.grid(row=1, column=0, sticky="ew", pady=(5, 0))

        chat_entry = ttk.Entry(entry_frame, width=40, background=self.bg_color)
        chat_entry.pack(side="left", fill="x", expand=True)

        send_btn = ttk.Button(entry_frame, text="Send", command=lambda: self.send_chat_message(chat_entry, chat_scrollable_frame))
        send_btn.pack(side="right")

        # Create scrollable tasks list
        canvas = tk.Canvas(tasks_container, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(tasks_container, orient="vertical", command=canvas.yview)
        self.tasks_frame = ttk.Frame(canvas)
        
        self.tasks_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.tasks_frame, anchor="nw", width=canvas.winfo_reqwidth())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Update tasks display when window resizes
        canvas.bind("<Configure>", lambda e: canvas.itemconfig("win", width=e.width-4))
        
        # Display tasks
        self.display_tasks()

    def send_chat_message(self, entry_widget, display_frame):
        message = entry_widget.get().strip()
        if not message:
            return

        # Display user message
        user_msg = ttk.Label(display_frame, text=f"You: {message}", background=self.bg_color, wraplength=280, anchor="w", justify="left")
        user_msg.pack(anchor="w", padx=5, pady=2)

        # Placeholder for AI response
        ai_msg = ttk.Label(display_frame, text="AI: (thinking...)", background=self.bg_color, wraplength=280, anchor="w", justify="left", foreground="gray")
        ai_msg.pack(anchor="w", padx=5, pady=2)

        t = ThreadWithReturnValue(target=self.get_ai_response, args=(message,))
        t.start()
        response = t.join()
        if response == 1:
            self.show_network_connection_error_page()
            return
        
        self.display_tasks()  # Refresh task view
        self.root.after(500, lambda: ai_msg.config(text=response))

        entry_widget.delete(0, tk.END)


    def get_ai_response(self, request:str):
        response = self.server.send_data("IZI\n240\n" + str(self.current_board['id']) + "\n" + str(request))
        if response:
            if response[0] == "IZI":
                if response[1] == '243':
                    return "I didn't quite catch that, try using different words like: create, edit and delete"
                elif response[1] == '241':
                    match response[2]:
                        case 'create':
                            card = json.loads(response[3])
                            self.tasks.append(card)
                            return "I created the card you requested!"
                        case 'edit':
                            card = json.loads(response[3])
                            for t in self.tasks:
                                if t["title"] == card["title"]:
                                    t["title"] = card["new_title"] if card["new_title"] else t["title"]
                                    t["description"] = card["description"] if card["description"] else t["description"]
                                    t["due_at"] = card["due_at"] if card["due_at"] != "" else t["due_at"]
                                    return "I edited the card by the name " + card["title"] + " to your liking!"
                        case 'delete':
                            for t in self.tasks:
                                if t["title"] == response[3]:
                                    self.tasks.remove(t)
                                    return "I removed the card you requested!"
            else:
                return 1
        else:
            return 1

    def display_tasks(self):
        # Clear existing tasks
        for widget in self.tasks_frame.winfo_children():
            widget.destroy()

        # Check if board exists
        board_exists = False
        for board in self.boards:
            if self.current_board["id"] == board["id"]:
                board_exists = True
                break
        if board_exists == False:
            self.show_boards_page()
            messagebox.showerror("Error", "The board you were viewing doesn't exists anymore!")
            
        # Get board tasks and apply filter
        board_tasks = [t for t in self.tasks if t["board_id"] == self.current_board["id"]]
        filtered_tasks = self.filter_tasks(board_tasks)
        
        if not filtered_tasks:
            no_tasks_label = ttk.Label(self.tasks_frame, text="No tasks found. Create your first task!", 
                                  font=("Roboto Condensed", 12))
            no_tasks_label.pack(pady=50)
            return
            
        # Group tasks by category
        task_by_category = {}
        
        # Add "No Category" group
        task_by_category["No Category"] = []
        
        # Initialize categories
        for category in self.categories:
            task_by_category[category["title"]] = []
            
        # Group tasks
        for task in filtered_tasks:
            category_title = "No Category"
            if task.get("category"):
                for category in self.categories:
                    if category["title"] == task["category"]:
                        category_title = category["title"]
                        break
            task_by_category[category_title].append(task)
            
        # Display tasks by category
        for category_title, tasks in task_by_category.items():
            if not tasks:
                continue
                
            # Category header
            category_frame = ttk.Frame(self.tasks_frame)
            category_frame.pack(fill=tk.X, pady=(15, 5), anchor="w")
            
            category_header = ttk.Label(category_frame, text=category_title, 
                                    font=("Roboto Condensed", 14, "bold"))
            category_header.pack(side=tk.LEFT)
            
            task_count = ttk.Label(category_frame, text=f"({len(tasks)} tasks)", 
                               font=("Roboto Condensed", 10))
            task_count.pack(side=tk.LEFT, padx=10, pady=3)
            
            # Tasks in this category
            for task in tasks:
                task_card = self.create_task_card(task)
                task_card.pack(fill=tk.X, pady=5)

    def create_task_card(self, task):
        # Card frame
        card = ttk.Frame(self.tasks_frame, borderwidth=1, relief="solid", padding=10)
        card.configure(style="TaskCard.TFrame")
        self.style.configure("TaskCard.TFrame", background=self.bg_color, bordercolor="#dddddd")
        
        # Task header
        header_frame = ttk.Frame(card)
        header_frame.pack(fill=tk.X)
        self.style.configure("TaskHeader.TFrame", background=self.bg_color)
        header_frame.configure(style="TaskHeader.TFrame")
        
        # Task title
        title = ttk.Label(header_frame, text=task["title"], font=("Roboto Condensed", 12, "bold"), wraplength=800)
        title.pack(side=tk.LEFT)
        self.style.configure("TaskTitle.TLabel", background=self.bg_color)
        title.configure(style="TaskTitle.TLabel")
        
        # Task actions
        actions_frame = ttk.Frame(header_frame)
        actions_frame.pack(side=tk.RIGHT)
        self.style.configure("TaskActions.TFrame", background=self.bg_color)
        actions_frame.configure(style="TaskActions.TFrame")
        
        edit_btn = ttk.Button(actions_frame, text="Edit", width=8,
                           command=lambda t=task: self.edit_task(t))
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(actions_frame, text="Delete", width=8,
                             command=lambda t=task: self.delete_task(t))
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Task info
        info_frame = ttk.Frame(card)
        info_frame.pack(fill=tk.X, pady=(10, 5))
        self.style.configure("TaskInfo.TFrame", background=self.bg_color)
        info_frame.configure(style="TaskInfo.TFrame")
        
        # Due date
        due_date_text = "No due date"
        if task.get("due_date") != 'None' and task.get("due_date") != 'NULL' and task["due_date"]:
            due_date = datetime.datetime.fromisoformat(task["due_date"])
            due_date_text = due_date.strftime("%b %d, %Y")
            
            # Highlight overdue tasks
            today = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            if due_date.date() < today.date():
                due_date_text = f"OVERDUE: {due_date_text}"
                due_date_label = ttk.Label(info_frame, text=f"Due: {due_date_text}", foreground="red")
            else:
                due_date_label = ttk.Label(info_frame, text=f"Due: {due_date_text}")
        else:
            due_date_label = ttk.Label(info_frame, text="No due date")
            
        due_date_label.pack(side=tk.LEFT, padx=(0, 15))
        self.style.configure("TaskDueDate.TLabel", background=self.bg_color)
        due_date_label.configure(style="TaskDueDate.TLabel")
        
        # Assigned person
        if task.get("assigned_to"):
            assigned_label = ttk.Label(info_frame, text=f"Assigned to: {task['assigned_to']}")
        else:
            assigned_label = ttk.Label(info_frame, text="Unassigned")
            
        assigned_label.pack(side=tk.LEFT)
        self.style.configure("TaskAssigned.TLabel", background=self.bg_color)
        assigned_label.configure(style="TaskAssigned.TLabel")
        
        # Task description if it exists
        if task.get("description"):
            description_frame = ttk.Frame(card)
            description_frame.pack(fill=tk.X, pady=(5, 0))
            self.style.configure("TaskDesc.TFrame", background=self.bg_color)
            description_frame.configure(style="TaskDesc.TFrame")
            
            description = ttk.Label(description_frame, text=task["description"], 
                                 wraplength=800, justify=tk.LEFT)
            description.pack(anchor="w")
            self.style.configure("TaskDesc.TLabel", background=self.bg_color)
            description.configure(style="TaskDesc.TLabel")
        
        return card

    def filter_tasks(self, tasks):
        filtered_tasks = tasks.copy()
        
        # Apply category filter
        if self.category_filter_var.get() != "All Categories":
            category_title = self.category_filter_var.get()

            filtered_tasks = [t for t in filtered_tasks if t.get("title") == category_title]
        
        # Apply date filter
        date_filter = self.date_filter_var.get()
        today = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        if date_filter == "Today":
            filtered_tasks = [t for t in filtered_tasks if t.get("due_date") and 
                            datetime.datetime.fromisoformat(t["due_date"]).date() == today.date()]
        elif date_filter == "Tomorrow":
            tomorrow = today + datetime.timedelta(days=1)
            filtered_tasks = [t for t in filtered_tasks if t.get("due_date") and 
                            datetime.datetime.fromisoformat(t["due_date"]).date() == tomorrow.date()]
        elif date_filter == "This Week":
            end_of_week = today + datetime.timedelta(days=7)
            filtered_tasks = [t for t in filtered_tasks if t.get("due_date") and 
                            today.date() <= datetime.datetime.fromisoformat(t["due_date"]).date() <= end_of_week.date()]
        elif date_filter == "Overdue":
            filtered_tasks = [t for t in filtered_tasks if t.get("due_date") and 
                            datetime.datetime.fromisoformat(t["due_date"]).date() < today.date()]
        
        # Sort tasks
        sort_by = self.sort_var.get()
        # if sort_by == "Due Date":
        #     # Sort by due date (tasks with no due date go at the end)
        #     filtered_tasks.sort(key=lambda t: datetime.datetime.fromisoformat(t["due_date"])
        #                       if t.get("due_date") != 'None' else datetime.datetime.max)
        if sort_by == "Title":
            filtered_tasks.sort(key=lambda t: t["title"].lower())
        elif sort_by == "Category":
            def get_category_title(task):
                if not task.get("category"):
                    return "zzz"  # To place "No Category" at the end
                for category in self.categories:
                    if category["title"] == task["category"]:
                        return category["title"].lower()
                return "zzz"
            filtered_tasks.sort(key=get_category_title)
            
        return filtered_tasks

    def apply_filters(self):
        self.display_tasks()

    def show_add_task_dialog(self):
        self.show_task_dialog()

    def show_task_dialog(self, task=None):
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Task" if not task else "Edit Task")
        dialog.geometry("500x500")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + (self.root.winfo_width() // 2) - 250,
            self.root.winfo_rooty() + (self.root.winfo_height() // 2) - 250))
            
        # Content frame
        content_frame = ttk.Frame(dialog, padding=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Task title
        ttk.Label(content_frame, text="Title:").grid(row=0, column=0, sticky="w", pady=(0, 10))
        title_entry = ttk.Entry(content_frame, width=40, background=self.bg_color)
        title_entry.grid(row=0, column=1, sticky="ew", pady=(0, 10))
        
        update = False
        if task:
            title_entry.insert(0, task["title"])
            update = True
        
        # Due date
        ttk.Label(content_frame, text="Due Date:").grid(row=1, column=0, sticky="w", pady=(0, 10))
        due_date_frame = ttk.Frame(content_frame)
        due_date_frame.grid(row=1, column=1, sticky="ew", pady=(0, 10))
        
        due_date_entry = DateEntry(due_date_frame, width=15, background=self.accent_color,
                                 foreground='white', borderwidth=2)
        due_date_entry.pack(side=tk.LEFT)
        
        no_due_date_var = tk.BooleanVar(value=False)
        no_due_date_check = ttk.Checkbutton(due_date_frame, text="No due date", 
                                        variable=no_due_date_var,
                                        command=lambda: self.toggle_due_date(due_date_entry, no_due_date_var))
        no_due_date_check.pack(side=tk.LEFT, padx=(10, 0))
        
        if task and task.get("due_date") != 'None' and task["due_date"]:
            due_date_entry.set_date(datetime.datetime.fromisoformat(task["due_date"]).date())
        else:
            no_due_date_var.set(True)
            due_date_entry.configure(state="disabled")
        
        # Category
        ttk.Label(content_frame, text="Category:").grid(row=2, column=0, sticky="w", pady=(0, 10))
        category_values = ["No Category"] + [c["title"] for c in self.categories]
        category_var = tk.StringVar(value="No Category")
        category_combo = ttk.Combobox(content_frame, textvariable=category_var, values=category_values)
        category_combo.grid(row=2, column=1, sticky="ew", pady=(0, 10))
        
        if task and task.get("category") != 'None' and task["category"]:
            for category in self.categories:
                if category["title"] == task["category"] != 'None':
                    category_var.set(category["title"])
                    break
        
        # Assigned to
        ttk.Label(content_frame, text="Assigned To:").grid(row=3, column=0, sticky="w", pady=(0, 10))
        users_values = ["No User"] + [u for u in self.users]
        users_var = tk.StringVar(value="No User")
        assigned_to_combo = ttk.Combobox(content_frame, textvariable=users_var, values=users_values)
        assigned_to_combo.grid(row=3, column=1, sticky="ew", pady=(0, 10))
        
        if task and task.get("assigned_to") != 'None' and task["assigned_to"]:
            for user in self.users:
                if user == task["assigned_to"] != 'None':
                    users_var.set(user)
                    break
        
        # Description
        ttk.Label(content_frame, text="Description:").grid(row=4, column=0, sticky="nw", pady=(0, 10))
        description_text = tk.Text(content_frame, width=40, height=10)
        description_text.grid(row=4, column=1, sticky="ew", pady=(0, 10))
        
        if task and task.get("description"):
            description_text.insert("1.0", task["description"])
        
        # Buttons
        button_frame = ttk.Frame(content_frame)
        button_frame.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(20, 0))
        
        cancel_btn = ttk.Button(button_frame, text="Cancel", command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        save_btn = ttk.Button(button_frame, text="Save", 
                           command=lambda: self.save_task(
                               dialog,
                               title_entry.get(),
                               task["title"] if task else None,
                               due_date_entry.get_date() if not no_due_date_var.get() else None,
                               category_var.get(),
                               users_var.get(),
                               description_text.get("1.0", "end-1c"),
                               update
                           ))
        save_btn.pack(side=tk.RIGHT)
        
        # Configure grid
        content_frame.columnconfigure(1, weight=1)
        
        # Make dialog modal
        dialog.grab_set()
        dialog.focus_set()
        
    def toggle_due_date(self, date_entry, no_date_var):
        if no_date_var.get():
            date_entry.configure(state="disabled")
        else:
            date_entry.configure(state="normal")

    def save_task(self, dialog, title, previous_title, due_date, category_title, assigned_to, description, update):
        if not title:
            messagebox.showerror("Error", "Title is required")
            return
        
        task_category = ""
        if category_title != "No Category":
            for category in self.categories:
                if category["title"] == category_title:
                    task_category = category["title"]
                    break
        
        # Format due date
        due_date_str = None
        if due_date:
            due_date_str = datetime.datetime.combine(
                due_date, 
                datetime.datetime.min.time()
            ).isoformat()
        
        # Create task data
        task_data = {
            "title": title,
            "board_id": self.current_board["id"],
            "due_date": due_date_str,
            "assigned_to": assigned_to,
            "description": description,
            "category" : task_category
        }
        
        # Update or create task
        if update:
            # Update existing task
            for i, task in enumerate(self.tasks):
                if task["title"] == previous_title:
                    task_data["created_at"] = task["created_at"]
                    self.tasks[i] = task_data
                    break
            
        else:
            # Create new task
            task_data["created_at"] = datetime.datetime.now().isoformat()
            self.tasks.append(task_data)
        
        t = ThreadWithReturnValue(target=self.save_task_network, args=(task_data, previous_title, update,))
        t.start()
        t.join()

        # Close dialog and refresh display
        dialog.destroy()
        self.display_tasks()
    
    def save_task_network(self, task_data, previous_title, update):
        if update:
            self.server.send_data(f"IZI\n222\n{previous_title}\n{task_data['board_id']}\n{json.dumps(task_data)}")
        else:
            self.server.send_data(f"IZI\n220\n{json.dumps(task_data)}")

    def edit_task(self, task):
        self.show_task_dialog(task)

    def delete_task(self, task):
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{task['title']}'?"):
            # Remove task from list
            self.tasks = [t for t in self.tasks if t["title"] != task["title"]]
            t = ThreadWithReturnValue(target=self.delete_task_network, args=(task,))
            t.start()
            t.join()
            self.display_tasks()

    def delete_task_network(self, task):
        self.server.send_data("IZI\n224\n" + json.dumps(task))

    def show_categories_dialog(self):
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Manage Categories")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + (self.root.winfo_width() // 2) - 200,
            self.root.winfo_rooty() + (self.root.winfo_height() // 2) - 200))
        
        # Content frame
        content_frame = ttk.Frame(dialog, padding=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        ttk.Label(content_frame, text="Board Categories", font=("Roboto Condensed", 16, "bold")).pack(anchor="w", pady=(0, 20))
        
        # Categories list
        categories_frame = ttk.Frame(content_frame)
        categories_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollable list
        canvas = tk.Canvas(categories_frame)
        scrollbar = ttk.Scrollbar(categories_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display categories
        self.display_categories_list(scrollable_frame, dialog)
        
        # New category
        add_frame = ttk.Frame(content_frame)
        add_frame.pack(fill=tk.X, pady=20)
        
        new_category_entry = ttk.Entry(add_frame)
        new_category_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        add_btn = ttk.Button(add_frame, text="Add Category", 
                          command=lambda: self.add_category(new_category_entry.get(), dialog, scrollable_frame))
        add_btn.pack(side=tk.RIGHT)
        
        # Close button
        close_btn = ttk.Button(content_frame, text="Close", command=dialog.destroy)
        close_btn.pack(anchor="e", pady=(10, 0))
        
        # Make dialog modal
        dialog.grab_set()
        dialog.focus_set()

    def show_add_category_dialog(self):
        title = simpledialog.askstring("New Category", "Enter category title:")
        if title:
            for c in self.categories:
                if c["title"].lower() == title.lower():
                    messagebox.showerror("Error", "Category already exists.")
                    return
            
            new_category = {
                "title": title,
                "board_id": self.current_board["id"],
            }
            self.categories.append(new_category)
            t = ThreadWithReturnValue(target=self.add_category_network, args=(new_category,))
            t.start()
            t.join()
            self.display_tasks()  # Refresh task view

    def add_category_network(self, category):
        data_to_send = "IZI\n230\n" + json.dumps(category)
        self.server.send_data(data=data_to_send)

    def show_users_dialog(self):
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Manage Users")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + (self.root.winfo_width() // 2) - 200,
            self.root.winfo_rooty() + (self.root.winfo_height() // 2) - 200))
        
        # Content frame
        content_frame = ttk.Frame(dialog, padding=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        ttk.Label(content_frame, text="Board Users", font=("Roboto Condensed", 16, "bold")).pack(anchor="w", pady=(0, 20))
        
        # Categories list
        categories_frame = ttk.Frame(content_frame)
        categories_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollable list
        canvas = tk.Canvas(categories_frame)
        scrollbar = ttk.Scrollbar(categories_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display categories
        self.display_users_list(scrollable_frame, dialog)
        
        # New category
        add_frame = ttk.Frame(content_frame)
        add_frame.pack(fill=tk.X, pady=20)
        
        new_category_entry = ttk.Entry(add_frame)
        new_category_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        add_btn = ttk.Button(add_frame, text="Add Category", 
                          command=lambda: self.add_category(new_category_entry.get(), dialog, scrollable_frame))
        add_btn.pack(side=tk.RIGHT)
        
        # Close button
        close_btn = ttk.Button(content_frame, text="Close", command=dialog.destroy)
        close_btn.pack(anchor="e", pady=(10, 0))
        
        # Make dialog modal
        dialog.grab_set()
        dialog.focus_set()

    def show_add_user_dialog(self):
        user = simpledialog.askstring("Add User", "Enter user name:")
        if user:
            for u in self.users:
                if u.lower() == user.lower():
                    messagebox.showerror("Error", "User already in board.")
                    return
            
            add_user = {
                "user" : user,
                "board_id": self.current_board["id"],
            }
            self.users.append(add_user["user"])
            t = ThreadWithReturnValue(target=self.add_user_network, args=(add_user,))
            t.start()
            result = t.join()
            if result == 1:
                messagebox.showerror("Error", "User doesn't exist")
            elif result ==  3:
                self.show_network_connection_error_page()
            self.display_tasks()  # Refresh task view

    def add_user_network(self, user):
        data_to_send = "IZI\n250\n" + json.dumps(user)
        result = self.server.send_data(data=data_to_send)
        if result[0] == "IZI":
            if result[1] == '251':
                return 2
            elif result[1] == '253':
                return 1
            else:
                return 3

    def display_categories_list(self, parent, dialog):
        # Clear existing categories
        for widget in parent.winfo_children():
            widget.destroy()
            
        if not self.categories:
            ttk.Label(parent, text="No categories. Add your first category below.").pack(pady=10)
            return
        
        board_categories = []
        for c in self.categories:
            if c["board_id"] == self.current_board["id"]:
                board_categories.append(c)
            
        if board_categories == []:
            ttk.Label(parent, text="No categories. Add your first category below.").pack(pady=10)
            return
        
        # Show categories
        for category in self.categories:
            category_frame = ttk.Frame(parent)
            category_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(category_frame, text=category["title"]).pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            edit_btn = ttk.Button(category_frame, text="Edit", width=6,
                               command=lambda c=category: self.edit_category(c, dialog, parent))
            edit_btn.pack(side=tk.LEFT, padx=5)
            
            delete_btn = ttk.Button(category_frame, text="Delete", width=6,
                                 command=lambda c=category: self.delete_category(c, dialog, parent))
            delete_btn.pack(side=tk.LEFT)

    def display_users_list(self, parent, dialog):
        # Clear existing categories
        for widget in parent.winfo_children():
            widget.destroy()
            
        # Show categories
        for user in self.users:
            user_frame = ttk.Frame(parent)
            user_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(user_frame, text=user).pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            delete_btn = ttk.Button(user_frame, text="Remove", width=6,
                                 command=lambda c=user: self.remove_user(c, dialog, parent))
            delete_btn.pack(side=tk.LEFT)

    def add_category(self, title, dialog, parent):
        if not title:
            messagebox.showerror("Error", "Category title is required")
            return
            
        # Check if category already exists
        for category in self.categories:
            if category["title"].lower() == title.lower():
                messagebox.showerror("Error", "Category already exists")
                return
        
        # Create new category
        new_category = {
            "title": title,
            "board_id": self.current_board["id"],
        }

        t = ThreadWithReturnValue(target=self.add_category_network, args=(new_category,))
        t.start()
        t.join()
        
        self.categories.append(new_category)
        self.display_categories_list(parent, dialog)

    def edit_category(self, category, dialog, parent):
        new_title = simpledialog.askstring("Edit Category", "Enter new category title:", initialvalue=category["title"])
        if new_title:
            # Check if category title already exists
            for c in self.categories:
                if c["title"].lower() == new_title.lower():
                    messagebox.showerror("Error", "Category already exists")
                    return
            
            t = ThreadWithReturnValue(target=self.edit_category_network, args=(category, new_title))
            self.display_categories_list(parent, dialog)

    def edit_category_network(self, category, new_title):
        self.server.send_data(f"IZI\n232\n{new_title}\n" + json.dumps(category))

    def remove_user(self, user, dialog, parent):

        if user is self.current_user:
            messagebox.showerror("Error", "Cannot Remove Yourself")
            return
        self.users.remove(user)

        for t in self.tasks:
            if t["assigned_to"] == user:
                t["assigned_to"] = "unassigned"

        # Remove category
        t = ThreadWithReturnValue(target=self.remove_user_network(user,))
        t.start()
        t.join()
        self.display_users_list(parent, dialog)

    def remove_user_network(self, user):
        self.server.send_data("IZI\n254\n" + user + "\n" + str(self.current_board["id"]))

    def delete_category(self, category, dialog, parent):
        # Check if category is in use
        category_tasks = [t for t in self.tasks if t["category"] != category["title"]]
        
        if category_tasks:
            if not messagebox.askyesno("Confirm Delete", 
                                     f"Category '{category['title']}' is used by {len(category_tasks)} tasks. " +
                                     "Deleting it will remove the category from these tasks. Continue?"):
                return
                
            # Remove category from tasks
            for task in self.tasks:
                if task["category"] == category["title"]:
                    task["category"] = None
        
        # Remove category
        self.categories = [c for c in self.categories if c["title"] != category["title"]]
        t = ThreadWithReturnValue(target=self.delete_category_network(category,))
        t.start()
        t.join()
        self.display_categories_list(parent, dialog)

    def delete_category_network(self, category):
        self.server.send_data("IZI\n234\n" + json.dumps(category))

    # ===== Helper Methods =====
    def create_app_header(self):
        # Header frame
        header_frame = ttk.Frame(self.main_container, padding=10)
        header_frame.pack(fill=tk.X)
        
        # App logo/title
        title_label = ttk.Label(header_frame, text="Task Management", font=("Roboto Condensed", 16, "bold"))
        title_label.pack(side=tk.LEFT)
        
        # User info
        user_frame = ttk.Frame(header_frame)
        user_frame.pack(side=tk.RIGHT)
        
        user_label = ttk.Label(user_frame, text=f"Logged in as {self.current_user}")
        user_label.pack(side=tk.LEFT, padx=(0, 10))
        
        logout_btn = ttk.Button(user_frame, text="Logout", command=self.logout)
        logout_btn.pack(side=tk.LEFT)
        
        # Separator
        separator = ttk.Separator(self.main_container, orient="horizontal")
        separator.pack(fill=tk.X, padx=10)

    def clear_main_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def logout(self):
        self.updater.stop()
        self.current_user = None
        self.current_board = None
        self.boards = []
        self.tasks = []
        self.categories = []
        self.show_login_page()
        