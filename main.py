import tkinter as tk
from tkinter import ttk, messagebox
import random

from questions import QUESTIONS
from leaderboard import save_score, get_top_players


class ZabaanQuest:

    def __init__(self, root):
        self.root = root
        self.root.title("Zabaan Quest")
        self.root.geometry("750x600")
        self.root.minsize(650, 520)
        self.root.configure(bg="#101827")

        self.name = ""
        self.language = "Urdu"
        self.difficulty = "Easy"

        self.questions = []
        self.current_index = 0
        self.score = 0
        self.correct_answers = 0

        self.time_left = 15
        self.timer_id = None
        self.answered = False

        self.colors = {
            "bg": "#101827",
            "card": "#1D2A3D",
            "accent": "#6366F1",
            "green": "#22C55E",
            "white": "#FFFFFF",
            "muted": "#AAB7C8"
        }

        self.home_screen()

    def clear_screen(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        for widget in self.root.winfo_children():
            widget.destroy()

    def make_label(self, parent, text, size=14, color=None):
        return tk.Label(
            parent,
            text=text,
            font=("Arial", size, "bold"),
            bg=self.colors["bg"],
            fg=color or self.colors["white"]
        )

    def home_screen(self):
        self.clear_screen()

        container = tk.Frame(
            self.root,
            bg=self.colors["bg"]
        )
        container.pack(expand=True, fill="both", padx=35, pady=30)

        self.make_label(
            container, "ZABAAN QUEST", 32, "#818CF8"
        ).pack(pady=(20, 5))

        self.make_label(
            container,
            "Learn Languages. Challenge Yourself.",
            13,
            self.colors["muted"]
        ).pack(pady=(0, 30))

        self.make_label(
            container, "Enter Your Name", 13
        ).pack(pady=5)

        self.name_entry = tk.Entry(
            container,
            font=("Arial", 14),
            justify="center",
            width=25
        )
        self.name_entry.pack(ipady=8, pady=8)

        self.make_label(
            container, "Select Language", 13
        ).pack(pady=8)

        self.language_var = tk.StringVar(value="Urdu")

        language_menu = ttk.Combobox(
            container,
            textvariable=self.language_var,
            values=["Urdu", "Pashto"],
            state="readonly",
            font=("Arial", 12),
            width=20
        )
        language_menu.pack(pady=5)

        self.make_label(
            container, "Select Difficulty", 13
        ).pack(pady=8)

        self.difficulty_var = tk.StringVar(value="Easy")

        difficulty_menu = ttk.Combobox(
            container,
            textvariable=self.difficulty_var,
            values=["Easy", "Medium", "Hard"],
            state="readonly",
            font=("Arial", 12),
            width=20
        )
        difficulty_menu.pack(pady=5)

        tk.Button(
            container,
            text="START GAME",
            font=("Arial", 13, "bold"),
            bg=self.colors["accent"],
            fg="white",
            activebackground="#4F46E5",
            relief="flat",
            cursor="hand2",
            command=self.start_game
        ).pack(pady=25, ipadx=35, ipady=10)

        tk.Button(
            container,
            text="VIEW LEADERBOARD",
            font=("Arial", 11, "bold"),
            bg=self.colors["card"],
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.leaderboard_screen
        ).pack(ipadx=20, ipady=8)

    def start_game(self):

        self.name = self.name_entry.get().strip()

        if not self.name:
            messagebox.showwarning(
                "Missing Name",
                "Please enter your name."
            )
            return

        self.language = self.language_var.get()
        self.difficulty = self.difficulty_var.get()

        self.questions = [
            q for q in QUESTIONS
            if q["difficulty"] == self.difficulty
        ]

        if len(self.questions) < 10:
            messagebox.showerror(
                "Not Enough Questions",
                "Add at least 10 questions for this difficulty."
            )
            return

        self.questions = random.sample(
            self.questions, 10
        )

        self.current_index = 0
        self.score = 0
        self.correct_answers = 0

        self.quiz_screen()

    def quiz_screen(self):
        self.clear_screen()

        container = tk.Frame(
            self.root,
            bg=self.colors["bg"]
        )
        container.pack(fill="both", expand=True, padx=35, pady=25)

        self.progress_label = self.make_label(
            container, "", 12, self.colors["muted"]
        )
        self.progress_label.pack(pady=8)

        self.score_label = self.make_label(
            container, "", 13, "#4ADE80"
        )
        self.score_label.pack(pady=5)

        self.timer_label = self.make_label(
            container, "", 16, "#FBBF24"
        )
        self.timer_label.pack(pady=10)

        self.question_card = tk.Frame(
            container,
            bg=self.colors["card"],
            padx=20,
            pady=35
        )
        self.question_card.pack(fill="x", pady=20)

        self.question_label = tk.Label(
            self.question_card,
            text="",
            font=("Arial", 25, "bold"),
            bg=self.colors["card"],
            fg="white",
            wraplength=550,
            justify="center"
        )
        self.question_label.pack()

        self.feedback_label = self.make_label(
            container, "", 13
        )
        self.feedback_label.pack(pady=10)

        self.option_buttons = []

        for i in range(4):
            button = tk.Button(
                container,
                text="",
                font=("Arial", 13, "bold"),
                bg=self.colors["card"],
                fg="white",
                activebackground=self.colors["accent"],
                relief="flat",
                cursor="hand2",
                command=lambda i=i: self.check_answer(i)
            )
            button.pack(fill="x", pady=5, ipady=9)
            self.option_buttons.append(button)

        self.next_button = tk.Button(
            container,
            text="NEXT QUESTION",
            font=("Arial", 12, "bold"),
            bg=self.colors["accent"],
            fg="white",
            relief="flat",
            state="disabled",
            command=self.next_question
        )
        self.next_button.pack(pady=15, ipadx=25, ipady=8)

        self.show_question()

    def show_question(self):

        self.answered = False
        self.time_left = 15

        question = self.questions[self.current_index]

        word = question["urdu"] if self.language == "Urdu" else question["pashto"]

        self.progress_label.config(
            text=f"QUESTION {self.current_index + 1} / 10"
        )

        self.score_label.config(
            text=f"Score: {self.score}"
        )

        self.question_label.config(
            text=f"What is the English meaning of:\n\n{word}"
        )

        self.feedback_label.config(text="")

        options = [
            question["english"]
        ]

        other_questions = [
            q for q in QUESTIONS
            if q["english"] != question["english"]
        ]

        distractors = random.sample(other_questions, 3)
        options.extend(q["english"] for q in distractors)

        random.shuffle(options)

        self.current_options = options
        self.current_answer = question["english"]

        for i, button in enumerate(self.option_buttons):
            button.config(
                text=options[i],
                state="normal",
                bg=self.colors["card"]
            )

        self.next_button.config(state="disabled")

        self.update_timer()

    def update_timer(self):

        self.timer_label.config(
            text=f"Time Left: {self.time_left} seconds"
        )

        if self.time_left <= 0:
            self.answered = True

            self.feedback_label.config(
                text=f"Time's up! Answer: {self.current_answer}",
                fg="#F87171"
            )

            for button in self.option_buttons:
                button.config(state="disabled")

            self.next_button.config(state="normal")
            return

        self.time_left -= 1

        self.timer_id = self.root.after(
            1000, self.update_timer
        )

    def check_answer(self, selected_index):

        if self.answered:
            return

        self.answered = True

        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        selected = self.current_options[selected_index]

        if selected == self.current_answer:

            self.score += 10
            self.correct_answers += 1

            self.feedback_label.config(
                text="Correct! +10 points",
                fg="#4ADE80"
            )

        else:

            self.feedback_label.config(
                text=f"Incorrect! Correct answer: {self.current_answer}",
                fg="#F87171"
            )

        for button in self.option_buttons:
            button.config(state="disabled")

        self.score_label.config(
            text=f"Score: {self.score}"
        )

        self.next_button.config(state="normal")

    def next_question(self):

        if self.current_index < len(self.questions) - 1:

            self.current_index += 1
            self.show_question()

        else:
            self.result_screen()

    def result_screen(self):

        self.clear_screen()

        accuracy = round(
            (self.correct_answers / 10) * 100, 1
        )

        save_score(
            self.name,
            self.score,
            accuracy
        )

        container = tk.Frame(
            self.root,
            bg=self.colors["bg"]
        )
        container.pack(expand=True, fill="both", padx=30)

        self.make_label(
            container, "QUIZ COMPLETED!", 28, "#4ADE80"
        ).pack(pady=25)

        self.make_label(
            container, f"Congratulations, {self.name}!", 17
        ).pack(pady=10)

        self.make_label(
            container, f"Final Score: {self.score}/100", 23, "#818CF8"
        ).pack(pady=15)

        self.make_label(
            container, f"Correct Answers: {self.correct_answers}/10", 15
        ).pack(pady=8)

        self.make_label(
            container, f"Accuracy: {accuracy}%", 15
        ).pack(pady=8)

        tk.Button(
            container,
            text="PLAY AGAIN",
            font=("Arial", 12, "bold"),
            bg=self.colors["accent"],
            fg="white",
            relief="flat",
            command=self.home_screen
        ).pack(pady=20, ipadx=35, ipady=10)

        tk.Button(
            container,
            text="VIEW LEADERBOARD",
            font=("Arial", 11, "bold"),
            bg=self.colors["card"],
            fg="white",
            relief="flat",
            command=self.leaderboard_screen
        ).pack(ipadx=20, ipady=8)

    def leaderboard_screen(self):

        self.clear_screen()

        container = tk.Frame(
            self.root,
            bg=self.colors["bg"]
        )
        container.pack(fill="both", expand=True, padx=30, pady=30)

        self.make_label(
            container, "TOP 10 PLAYERS", 25, "#818CF8"
        ).pack(pady=20)

        players = get_top_players()

        if not players:
            self.make_label(
                container, "No scores yet!", 14
            ).pack(pady=20)

        for index, player in enumerate(players, start=1):

            text = (
                f"{index}. {player['name']}  |  "
                f"Score: {player['score']}  |  "
                f"Accuracy: {player['accuracy']}%"
            )

            self.make_label(
                container, text, 12
            ).pack(pady=7)

        tk.Button(
            container,
            text="BACK TO HOME",
            font=("Arial", 12, "bold"),
            bg=self.colors["accent"],
            fg="white",
            relief="flat",
            command=self.home_screen
        ).pack(pady=25, ipadx=25, ipady=8)


if __name__ == "__main__":

    root = tk.Tk()

    app = ZabaanQuest(root)

    root.mainloop()