
# Michael Strus
# 7th December, 2026
# Vocab Quest - Tkinter GUI
# CIS-117 Final Project

from tkinter import *
from tkinter import messagebox
from dotenv import load_dotenv
from google import genai
import json

from database import (
    initialize_database,
    save_vocabulary,
    save_quiz_result,
    get_saved_vocabulary,
    get_quiz_results
)


class Window:
    """Create the Vocabulary Quest graphical user interface."""

    def __init__(self):
        """Set up the main window and its widgets."""

        load_dotenv()
        self.client = genai.Client()
        initialize_database()

        self.window = Tk()
        self.window.title("Vocabulary Quest")
        self.window.geometry("900x750")

        self.language_label = Label(
            self.window, text="Enter language:"
        )
        self.language_label.grid(
            row=0, column=0, sticky=W, padx=10, pady=5
        )

        self.language_entry = Entry(self.window, width=30)
        self.language_entry.insert(0, "Spanish")
        self.language_entry.grid(row=0, column=1, sticky=W)

        self.topic_label = Label(
            self.window, text="Enter vocabulary topic:"
        )
        self.topic_label.grid(
            row=1, column=0, sticky=W, padx=10, pady=5
        )

        self.topic_entry = Entry(self.window, width=30)
        self.topic_entry.grid(row=1, column=1, sticky=W)

        Button(
            self.window,
            text="GENERATE VOCABULARY",
            command=self.generate_vocabulary
        ).grid(row=2, column=0, columnspan=2, pady=10)

        Button(
            self.window,
            text="REVIEW SAVED WORK",
            command=self.review_saved_work
        ).grid(row=3, column=0, columnspan=2, pady=5)

        self.output = Text(
            self.window,
            width=85,
            height=20,
            wrap=WORD
        )
        self.output.grid(
            row=4,
            column=0,
            columnspan=3,
            padx=10,
            pady=10
        )

        # Separate area for quiz answers and buttons
        self.quiz_frame = Frame(self.window)
        self.quiz_frame.grid(
            row=5,
            column=0,
            columnspan=3,
            pady=10
        )

        self.window.mainloop()

    def generate_vocabulary(self):
        """Generate vocabulary and a quiz using Gemini."""

        language = self.language_entry.get().strip()
        topic = self.topic_entry.get().strip()

        if not language or not topic:
            messagebox.showerror(
                "Missing Information",
                "Please enter both a language and a topic."
            )
            return

        # Clear previous output and quiz controls
        self.output.delete("1.0", END)

        for widget in self.quiz_frame.winfo_children():
            widget.destroy()

        self.output.insert(END, "Generating vocabulary...\n")
        self.window.update()

        try:
            prompt = f"""
            Create exactly 10 beginner-level {language} vocabulary words
            about {topic}.

            For each word include:
            1. The word in the requested language.
            2. Pronunciation using English letters.
            3. English translation.
            4. An example sentence in the requested language.
            5. English translation of the example sentence.
            """

            response = self.client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            vocabulary = response.text

            if not vocabulary:
                raise ValueError(
                    "Gemini did not return any vocabulary."
                )

            session_id = save_vocabulary(
                language, topic, vocabulary
            )

            self.output.delete("1.0", END)
            self.output.insert(
                END, "YOUR VOCABULARY LIST\n\n" + vocabulary
            )

            quiz_prompt = f"""
            Create exactly 5 beginner vocabulary quiz questions
            based ONLY on this vocabulary list:

            {vocabulary}

            Include translation, sentence-completion, and matching
            questions. Each question must have four choices labeled
            A, B, C, and D.

            Return ONLY valid JSON in this format:
            {{
                "questions": [
                    {{
                        "question": "Example question?",
                        "choices": {{
                            "A": "Choice one",
                            "B": "Choice two",
                            "C": "Choice three",
                            "D": "Choice four"
                        }},
                        "answer": "A"
                    }}
                ]
            }}
            """

            quiz_response = self.client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=quiz_prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )

            quiz_data = json.loads(quiz_response.text)
            self.questions = quiz_data["questions"]

            if not self.questions:
                raise ValueError(
                    "Gemini did not return any quiz questions."
                )

            # Check that each question has the required information
            for question in self.questions:
                if not all(
                    key in question
                    for key in ("question", "choices", "answer")
                ):
                    raise ValueError(
                        "A quiz question is missing required information."
                    )

                if not all(
                    letter in question["choices"]
                    for letter in ("A", "B", "C", "D")
                ):
                    raise ValueError(
                        "A quiz question must have four choices."
                    )

                if question["answer"].upper() not in [
                    "A", "B", "C", "D"
                ]:
                    raise ValueError(
                        "A quiz question has an invalid correct answer."
                    )

            self.session_id = session_id
            self.current_question = 0
            self.score = 0

            self.show_question()

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Something went wrong:\n{error}"
            )

    def show_question(self):
        """Display the current quiz question and answer choices."""

        if self.current_question >= len(self.questions):
            self.finish_quiz()
            return

        question = self.questions[self.current_question]

        self.output.insert(
            END,
            f"\n\nQUESTION {self.current_question + 1}\n"
        )
        self.output.insert(
            END, question["question"] + "\n"
        )

        for letter, choice in question["choices"].items():
            self.output.insert(
                END, f"{letter}. {choice}\n"
            )

        # Remove any old quiz controls
        for widget in self.quiz_frame.winfo_children():
            widget.destroy()

        # Create a separate answer label
        Label(
            self.quiz_frame,
            text="Enter your answer (A, B, C, or D):"
        ).grid(row=0, column=0, padx=5, pady=5)

        # Create the answer entry box
        self.answer_entry = Entry(
            self.quiz_frame,
            width=10,
            bg="white",
            fg="black",
            insertbackground="black"
        )
        self.answer_entry.grid(
            row=0, column=1, padx=5, pady=5
        )
        self.answer_entry.focus_set()

        # Create the submit button
        self.submit_button = Button(
            self.quiz_frame,
            text="SUBMIT ANSWER",
            command=self.check_answer
        )
        self.submit_button.grid(
            row=0, column=2, padx=5, pady=5
        )

        # Allow pressing Enter to submit an answer
        self.answer_entry.bind(
            "<Return>",
            lambda event: self.check_answer()
        )

        # Scroll the output to the newest question
        self.output.see(END)

    def check_answer(self):
        """Check the user's answer and move to the next question."""

        answer = self.answer_entry.get().strip().upper()

        if answer not in ["A", "B", "C", "D"]:
            messagebox.showerror(
                "Invalid Answer",
                "Please enter A, B, C, or D."
            )
            self.answer_entry.focus_set()
            return

        question = self.questions[self.current_question]

        if answer == question["answer"].upper():
            self.score += 1
            self.output.insert(END, "\nCorrect!\n")
        else:
            self.output.insert(END, "\nIncorrect.\n")

        # Clear the answer controls before the next question
        for widget in self.quiz_frame.winfo_children():
            widget.destroy()

        self.current_question += 1
        self.show_question()

    def finish_quiz(self):
        """Display the final score and save the quiz result."""

        total = len(self.questions)

        self.output.insert(
            END,
            f"\n\nQUIZ COMPLETE!\nYour score: {self.score}/{total}\n"
        )

        self.output.insert(
            END, "\nCORRECT ANSWERS\n"
        )

        for number, question in enumerate(
            self.questions, start=1
        ):
            correct_letter = question["answer"].upper()
            correct_choice = question["choices"][correct_letter]

            self.output.insert(
                END,
                f"{number}. {correct_letter}. {correct_choice}\n"
            )

        save_quiz_result(
            self.session_id, self.score, total
        )

        # Remove the quiz input controls
        for widget in self.quiz_frame.winfo_children():
            widget.destroy()

        self.output.see(END)

        messagebox.showinfo(
            "Quiz Complete",
            f"You scored {self.score}/{total}!"
        )

    def review_saved_work(self):
        """Display previously saved vocabulary and quiz results."""

        self.output.delete("1.0", END)

        # Remove any quiz controls
        for widget in self.quiz_frame.winfo_children():
            widget.destroy()

        self.output.insert(
            END, "SAVED VOCABULARY\n\n"
        )

        sessions = get_saved_vocabulary()

        if not sessions:
            self.output.insert(
                END, "No saved vocabulary yet.\n"
            )
        else:
            for session in sessions:
                self.output.insert(
                    END,
                    f"Language: {session[1]}\n"
                    f"Topic: {session[2]}\n"
                    f"{session[3]}\n"
                    f"Date: {session[4]}\n\n"
                )

        self.output.insert(
            END, "\nSAVED QUIZ RESULTS\n\n"
        )

        results = get_quiz_results()

        if not results:
            self.output.insert(
                END, "No saved quiz results yet.\n"
            )
        else:
            for result in results:
                self.output.insert(
                    END,
                    f"Language: {result[0]}\n"
                    f"Topic: {result[1]}\n"
                    f"Score: {result[2]}/{result[3]}\n"
                    f"Date: {result[4]}\n\n"
                )

        self.output.see(END)


if __name__ == "__main__":
    main_window = Window()
