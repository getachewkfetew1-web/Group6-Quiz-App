"""Interactive Quiz and Examination Practice Application
Computer Programming II - Group 6
"""
# Standard library modules: hashlib (password hashing), json (saving accounts),
# os (file paths), random (random questions), tkinter (GUI), turtle (score chart),
# datetime (date and time of each result)
import hashlib
import json
import os
import random
import tkinter as tk
import turtle
from datetime import datetime
from tkinter import messagebox, ttk

# users.json and results.txt are saved in the same folder as this file
FOLDER = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(FOLDER, "users.json")
RESULTS_FILE = os.path.join(FOLDER, "results.txt")
# Colours and font used across the whole interface
DARK, BLUE, GREEN, BG = "#1e1b4b", "#4f46e5", "#16a34a", "#f3f4f6"
LIGHT, GREY, PALE_GREEN, MUTED = "#eef2ff", "#e5e7eb", "#dcfce7", "#6b7280"
FONT = "Segoe UI"

# Each row: category, question, 4 options, position of the correct option (0-3)
QUESTIONS = [
    ("Python Basics", "Which keyword defines a function?", ["func", "def", "define", "lambda"], 1),
    ("Python Basics", "Which symbol starts a comment?", ["//", "/*", "#", "--"], 2),
    ("Python Basics", "What is the type of 3.14?", ["int", "str", "float", "bool"], 2),
    ("Data Structures", "Which data structure stores key-value pairs?", ["list", "tuple", "dictionary", "set"], 2),
    ("Data Structures", "Which one cannot be changed?", ["list", "tuple", "set", "dictionary"], 1),
    ("Data Structures", "Which removes duplicate values?", ["set", "list", "tuple", "string"], 0),
    ("Control Flow", "Which loop repeats while a condition is true?", ["for", "if", "while", "try"], 2),
    ("Control Flow", "Which keyword exits a loop?", ["stop", "break", "exit", "pass"], 1),
    ("Control Flow", "What does range(3) give?", ["1,2,3", "0,1,2", "0,1,2,3", "3"], 1),
    ("OOP", "Which method runs when an object is created?", ["__init__", "__str__", "start", "new"], 0),
    ("OOP", "What is a class?", ["A loop", "A blueprint for objects", "A file", "A variable"], 1),
    ("OOP", "Using a parent class's features is called?", ["Looping", "Casting", "Inheritance", "Sorting"], 2),
    ("Files and Errors", "Which mode adds to the end of a file?", ["r", "w", "a", "x"], 2),
    ("Files and Errors", "Which block handles an error?", ["except", "else", "def", "with"], 0),
    ("Files and Errors", "Which function opens a file?", ["file()", "open()", "read()", "load()"], 1),
]


# Handles account registration and login
class UserManager:
    """Saves accounts in a file. Passwords are stored as hashes, not plain text."""

    # Load saved accounts; start with an empty dictionary if the file is missing or damaged
    def __init__(self):
        try:
            with open(USERS_FILE, encoding="utf-8") as file:
                self.users = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            self.users = {}

    # Turn a password into a SHA-256 hash so the plain text is never stored
    def hide(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    # Validate a new account and save it; returns an error message, or "" on success
    def register(self, name, password):
        if len(name) < 3 or len(password) < 4:
            return "Username needs 3+ and password 4+ characters."
        if name in self.users:
            return "This username already exists."
        self.users[name] = self.hide(password)
        with open(USERS_FILE, "w", encoding="utf-8") as file:
            json.dump(self.users, file)
        return ""

    # True only when the username exists and the password hash matches
    def login(self, name, password):
        return self.users.get(name) == self.hide(password)


# Controls the whole interface and the quiz logic
class QuizApp:
    # Build the main window: menu, header and the body area where the pages are shown
    def __init__(self, root):
        self.root = root
        self.users = UserManager()
        self.user = ""
        self.timer = None
        root.title("Quiz and Examination Practice Application")
        root.geometry("1100x700")
        root.minsize(900, 650)
        try:
            root.state("zoomed")  # maximized window (Windows)
        except tk.TclError:
            pass
        root.configure(bg=BG)
        self.make_menu()
        header = tk.Frame(root, bg=DARK, padx=30, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="Quiz & Exam Practice", bg=DARK, fg="white",
                 font=(FONT, 17, "bold")).pack(side="left")
        tk.Label(header, text="Computer Programming II  |  Group 6", bg=DARK,
                 fg="#a5b4fc", font=(FONT, 10)).pack(side="right")
        self.body = tk.Frame(root, bg=BG)
        self.body.pack(expand=True, fill="both", padx=40, pady=15)
        self.show_login()

    # Create the File (Logout, Exit) and Help (How to use, About) menus
    def make_menu(self):
        menu = tk.Menu(self.root)
        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Logout", command=self.logout)
        file_menu.add_command(label="Exit", command=self.root.destroy)
        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="How to use", command=lambda: messagebox.showinfo(
            "How to use", "Login, choose the quiz settings, answer and press Finish."))
        help_menu.add_command(label="About", command=lambda: messagebox.showinfo(
            "About", "Quiz and Examination Practice Application\nGroup 6"))
        menu.add_cascade(label="File", menu=file_menu)
        menu.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=menu)

    # Return to the login page; a running quiz is stopped first
    def logout(self):
        if self.timer:  # stop a running quiz
            self.root.after_cancel(self.timer)
            self.timer = None
        self.user = ""
        self.show_login()

    # ----- helper methods -----
    def clear(self):
        self.root.unbind("<Return>")
        for widget in self.body.winfo_children():
            widget.destroy()

    def label(self, text, size=11, parent=None):
        item = tk.Label(parent or self.body, text=text, bg=BG, font=("Segoe UI", size), wraplength=650)
        item.pack(pady=5)
        return item

    def button(self, text, command, color=BLUE, parent=None, side="top"):
        item = tk.Button(parent or self.body, text=text, command=command, bg=color, fg="white",
                         font=("Segoe UI", 11, "bold"), width=18, pady=4)
        item.pack(side=side, pady=5, padx=5)
        return item

    # ----- login page -----
    # Login page: a card with User name and Password fields and two buttons
    def show_login(self):
        self.clear()
        card = tk.Frame(self.body, bg="white", padx=40, pady=30,
                        highlightthickness=1, highlightbackground="#9ca3af")
        card.pack(pady=50)
        tk.Label(card, text="User Login", bg="white", font=(FONT, 19)).grid(
            row=0, column=0, columnspan=2, sticky="w")
        tk.Frame(card, bg="#8b8185", height=4, width=380).grid(
            row=1, column=0, columnspan=2, sticky="we", pady=(8, 10))
        fields = []
        for row, (text, mask) in enumerate((("User name", ""), ("Password", "*")), 2):
            tk.Label(card, text=text, bg="white", font=(FONT, 13)).grid(
                row=row, column=0, sticky="w", pady=10)
            entry = tk.Entry(card, font=(FONT, 13), width=22, show=mask, relief="solid", bd=1)
            entry.grid(row=row, column=1, sticky="w", ipady=4, padx=(15, 0))
            fields.append(entry)
        name, password = fields
        name.focus()

        # Check the typed username and password
        def login():
            if self.users.login(name.get().strip(), password.get()):
                self.user = name.get().strip()
                self.show_setup()
            else:
                messagebox.showerror("Login failed", "Wrong username or password.")

        # Create a new account and tell the user the result in a message box
        def register():
            try:
                error = self.users.register(name.get().strip(), password.get())
            except OSError:
                error = "The account could not be saved."
            if error:
                messagebox.showwarning("Register", error)
            else:
                messagebox.showinfo("Register", "Account created. You can now login.")

        buttons = tk.Frame(card, bg="white")
        buttons.grid(row=4, column=0, columnspan=2, sticky="w", pady=(20, 0))
        for text, command, color in (("Log in", login, "#4a6da7"),
                                     ("Create account", register, GREEN)):
            tk.Button(buttons, text=text, command=command, bg=color, fg="white",
                      font=(FONT, 11, "bold"), padx=18, pady=6).pack(side="left", padx=(0, 10))
        self.root.bind("<Return>", lambda event: login())

    # ----- setup page -----
    # Setup page: the user chooses the category, number of questions and time limit
    def show_setup(self):
        self.clear()
        self.label(f"Welcome, {self.user}!", 20)
        self.label("Category")
        categories = ["All"] + sorted({q[0] for q in QUESTIONS})
        category = ttk.Combobox(self.body, values=categories, state="readonly", width=28)
        category.set("All")
        category.pack()
        self.label("Number of questions")
        count = tk.Spinbox(self.body, from_=1, to=len(QUESTIONS), width=10)
        count.pack()
        self.label("Time limit (minutes)")
        minutes = tk.Spinbox(self.body, from_=1, to=60, width=10)
        minutes.pack(pady=(0, 10))

        # Validate the numbers, pick random questions, then start the quiz and the timer
        def start():
            try:
                number, limit = int(count.get()), int(minutes.get())
                if number < 1 or not 1 <= limit <= 60:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid input", "Enter positive numbers (time: 1-60).")
                return
            pool = [q for q in QUESTIONS if category.get() in ("All", q[0])]
            self.quiz = random.sample(pool, min(number, len(pool)))
            self.answers = [tk.IntVar(value=-1) for _ in self.quiz]
            self.index, self.seconds = 0, limit * 60
            self.show_question()
            self.tick()

        self.button("Start Quiz", start)
        self.button("Logout", self.logout, DARK)

    # ----- quiz page -----
    # Quiz page: draw the current question, progress bar, answer boxes and navigation
    def show_question(self):
        self.clear()
        category, text, options, _ = self.quiz[self.index]
        top = tk.Frame(self.body, bg=BG)
        top.pack(fill="x")
        tk.Label(top, text=f"Question {self.index + 1} of {len(self.quiz)}", bg=BG,
                 font=(FONT, 14, "bold")).pack(side="left")
        self.clock = tk.Label(top, bg=LIGHT, fg=BLUE, font=(FONT, 12, "bold"), padx=15, pady=6)
        self.clock.pack(side="right")
        self.show_time()
        bar = tk.Frame(self.body, bg=GREY, height=12)
        bar.pack(fill="x", pady=10)
        # the blue part of the progress bar grows with the question number
        tk.Frame(bar, bg=BLUE).place(relwidth=(self.index + 1) / len(self.quiz), relheight=1)

        # navigation is packed from the bottom so it stays visible
        row = tk.Frame(self.body, bg=BG)
        row.pack(side="bottom", fill="x", pady=(5, 0))
        if self.index > 0:
            self.nav_button(row, "\u2190  Previous", lambda: self.move(-1), GREY, "black", "left")
        self.nav_button(row, "Finish", self.confirm_finish, GREEN, "white", "right")
        if self.index < len(self.quiz) - 1:
            self.nav_button(row, "Next  \u2192", lambda: self.move(1), BLUE, "white", "right")
        numbers = tk.Frame(self.body, bg=BG)
        numbers.pack(side="bottom", pady=8)
        # numbered buttons: blue = current question, green = answered, white = not answered
        for i, answer in enumerate(self.answers):
            if i == self.index:
                back, front = BLUE, "white"
            elif answer.get() >= 0:
                back, front = PALE_GREEN, GREEN
            else:
                back, front = "white", MUTED
            tk.Button(numbers, text=i + 1, width=3, bg=back, fg=front, relief="flat",
                      font=(FONT, 10, "bold"), command=lambda i=i: self.jump(i)
                      ).pack(side="left", padx=2)

        card = tk.Frame(self.body, bg="white", padx=28, pady=18)
        card.pack(fill="both", expand=True)
        tk.Label(card, text=category.upper(), bg=LIGHT, fg=BLUE, padx=10, pady=3,
                 font=(FONT, 9, "bold")).pack(anchor="w")
        tk.Label(card, text=text, bg="white", font=(FONT, 15, "bold"),
                 wraplength=800).pack(anchor="w", pady=10)
        for number, option in enumerate(options):
            chosen = self.answers[self.index].get() == number
            color = LIGHT if chosen else "white"
            box = tk.Frame(card, bg=color, padx=10, pady=7, cursor="hand2",
                           highlightthickness=2, highlightbackground=BLUE if chosen else GREY)
            box.pack(fill="x", pady=4)
            letter = tk.Label(box, text="ABCD"[number], width=3, bg=BLUE if chosen else BG,
                              fg="white" if chosen else MUTED, font=(FONT, 11, "bold"))
            letter.pack(side="left")
            answer_text = tk.Label(box, text=option, bg=color, font=(FONT, 12))
            answer_text.pack(side="left", padx=12)
            for widget in (box, letter, answer_text):
                widget.bind("<Button-1>", lambda event, n=number: self.choose(n))

    # Helper that creates a flat Previous, Next or Finish button
    def nav_button(self, parent, text, command, color, text_color, side):
        tk.Button(parent, text=text, command=command, bg=color, fg=text_color, relief="flat",
                  font=(FONT, 11, "bold"), width=11, pady=7).pack(side=side, padx=5)

    # Save the chosen answer and redraw the question so it is highlighted
    def choose(self, number):
        self.answers[self.index].set(number)
        self.show_question()

    # Go directly to the question with the given index
    def jump(self, index):
        self.index = index
        self.show_question()

    # Go to the next (+1) or the previous (-1) question
    def move(self, step):
        self.index += step
        self.show_question()

    # Show the remaining time as MM:SS
    def show_time(self):
        self.clock.config(text=f"Time left  {self.seconds // 60:02}:{self.seconds % 60:02}")

    # Runs every second: update the clock and finish the quiz when the time is over
    def tick(self):
        self.show_time()
        if self.seconds <= 0:
            self.finish()
        else:
            self.seconds -= 1
            self.timer = self.root.after(1000, self.tick)

    # Ask for confirmation and tell the user how many questions are unanswered
    def confirm_finish(self):
        missed = sum(answer.get() == -1 for answer in self.answers)
        if messagebox.askyesno("Finish", f"Unanswered: {missed}. Submit the quiz?"):
            if self.timer:  # the time may have ended while the box was open
                self.finish()

    # ----- result page -----
    # Calculate the score, save it in results.txt and show the result page
    def finish(self):
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None
        score = sum(a.get() == q[3] for q, a in zip(self.quiz, self.answers))
        percent = score / len(self.quiz) * 100
        try:
            with open(RESULTS_FILE, "a", encoding="utf-8") as file:
                file.write(f"{datetime.now():%Y-%m-%d %H:%M} | {self.user} | "
                           f"{score}/{len(self.quiz)} | {percent:.0f}%\n")
        except OSError:
            messagebox.showwarning("File error", "The result could not be saved.")
        self.clear()
        self.label(f"{self.user}, your score: {score}/{len(self.quiz)} ({percent:.0f}%)", 18)
        self.label("Passed" if percent >= 50 else "Failed. Try again.", 13)
        self.draw_chart(percent)
        self.button("Review answers", self.show_review)
        self.button("New quiz", self.show_setup, GREEN)
        self.button("Logout", self.logout, DARK)

    def draw_chart(self, percent):
        """Uses Turtle to draw a circle that shows the score."""
        canvas = tk.Canvas(self.body, width=220, height=200, bg=BG, highlightthickness=0)
        canvas.pack()
        screen = turtle.TurtleScreen(canvas)
        screen.bgcolor(BG)
        screen.tracer(0)
        pen = turtle.RawTurtle(screen)
        pen.hideturtle()
        pen.width(18)
        # first a full grey circle, then a green arc that shows the percentage
        for color, angle in (("#d1d5db", 360), (GREEN, percent * 3.6)):
            pen.penup()
            pen.goto(0, -75)
            pen.setheading(0)
            pen.pendown()
            pen.color(color)
            if angle > 0:
                pen.circle(75, angle)
        pen.penup()
        pen.goto(0, -12)
        pen.color(DARK)
        pen.write(f"{percent:.0f}%", align="center", font=("Segoe UI", 18, "bold"))
        screen.update()

    # Open a new window that lists every question with the chosen and correct answers
    def show_review(self):
        window = tk.Toplevel(self.root)
        window.title("Review answers")
        box = tk.Text(window, width=75, height=25, wrap="word", font=("Segoe UI", 11))
        box.pack(fill="both", expand=True)
        for number, (question, answer) in enumerate(zip(self.quiz, self.answers), 1):
            _, text, options, correct = question
            chosen = options[answer.get()] if answer.get() >= 0 else "Not answered"
            box.insert("end", f"{number}. {text}\n   Your answer: {chosen}\n"
                              f"   Correct answer: {options[correct]}\n\n")
        box.config(state="disabled")


# Start the application
if __name__ == "__main__":
    main_window = tk.Tk()
    QuizApp(main_window)
    main_window.mainloop()
