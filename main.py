# Michael Strus
# 5th December, 2026
# Vocabulary Quest - Parts 1, 2, and 3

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


def review_saved_work():
    """Display previously saved vocabulary and quiz results."""

    print("\nSAVED VOCABULARY")
    print("----------------")

    sessions = get_saved_vocabulary()

    if not sessions:
        print("No saved vocabulary yet.")
    else:
        for session in sessions:
            print(f"\nLanguage: {session[1]}")
            print(f"Topic: {session[2]}")
            print(f"Vocabulary:\n{session[3]}")
            print(f"Date: {session[4]}")

    print("\nSAVED QUIZ RESULTS")
    print("----------------")

    results = get_quiz_results()

    if not results:
        print("No saved quiz results yet.")
    else:
        for result in results:
            print(f"\nLanguage: {result[0]}")
            print(f"Topic: {result[1]}")
            print(f"Score: {result[2]}/{result[3]}")
            print(f"Date: {result[4]}")


def generate_vocabulary_and_quiz():
    """Generate vocabulary, conduct a quiz, and save the results."""

    language = "Spanish"
    topic = input("Enter a vocabulary topic: ")

    prompt = f"""
    Create exactly 10 beginner-level {language} vocabulary words
    about {topic}.

    For each word include:
    1. The Spanish word.
    2. Pronunciation written using English letters.
    3. English translation.
    4. One example sentence in Spanish.
    5. English translation of the example sentence.

    Use clear formatting.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    print("\nYOUR VOCABULARY LIST")
    print("----------------")
    print(response.text)

    session_id = save_vocabulary(language, topic, response.text)

    print("\nYour vocabulary has been saved!")

    print("\nGENERATING YOUR QUIZ...")

    quiz_prompt = f"""
    Create exactly 5 beginner Spanish vocabulary quiz questions
    based ONLY on this vocabulary list:

    {response.text}

    Include a mixture of:
    - Translation questions.
    - Sentence-completion questions.
    - Matching a Spanish word with its English meaning.

    Return ONLY valid JSON in this format:

    {{
        "questions": [
            {{
                "question": "What does hola mean?",
                "choices": {{
                    "A": "Goodbye",
                    "B": "Hello",
                    "C": "Please",
                    "D": "Thank you"
                }},
                "answer": "B"
            }}
        ]
    }}

    Each question must have four choices labeled A, B, C, D.
    The answer must be one letter only.
    """

    quiz_response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=quiz_prompt,
        config={"response_mime_type": "application/json"}
    )

    quiz_data = json.loads(quiz_response.text)
    questions = quiz_data["questions"]

    score = 0

    print("\nVOCABULARY QUIZ")
    print("----------------")

    for number, question in enumerate(questions, start=1):
        print(f"\nQuestion {number}: {question['question']}")

        for letter, choice in question["choices"].items():
            print(f"{letter}. {choice}")

        answer = input("Your answer (A, B, C, or D): ").strip().upper()

        while answer not in ["A", "B", "C", "D"]:
            answer = input("Please enter A, B, C, or D: ").strip().upper()

        if answer == question["answer"]:
            print("Correct!")
            score += 1
        else:
            print("Incorrect.")

    print("\nQUIZ RESULTS")
    print("----------------")
    print(f"Your score: {score}/{len(questions)}")

    save_quiz_result(session_id, score, len(questions))

    print("Your quiz result has been saved!")

    print("\nCORRECT ANSWERS")
    print("----------------")

    for number, question in enumerate(questions, start=1):
        correct_letter = question["answer"]
        correct_choice = question["choices"][correct_letter]
        print(f"{number}. {correct_letter}. {correct_choice}")


def main():
    """Start Vocabulary Quest and display the main menu."""

    load_dotenv()

    global client
    client = genai.Client()

    initialize_database()

    print("\nVOCABULARY QUEST")
    print("----------------")
    print("1. Generate new vocabulary and take a quiz")
    print("2. Review saved vocabulary and quiz results")

    choice = input("\nChoose an option (1 or 2): ")

    if choice == "1":
        generate_vocabulary_and_quiz()

    elif choice == "2":
        review_saved_work()

    else:
        print("Invalid choice. Please run the program again.")


if __name__ == "__main__":
    main()
