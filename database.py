# Michael Strus
# 6th December, 2026
# Vocabulary Quest - SQLite database functions

import sqlite3


def connect_database():
    """Connect to the Vocabulary Quest database."""
    connection = sqlite3.connect("vocabulary_quest.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create the tables needed to save vocabulary and quiz results."""
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT NOT NULL,
            topic TEXT NOT NULL,
            vocabulary TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES study_sessions(id)
        )
    """)

    connection.commit()
    connection.close()


def save_vocabulary(language, topic, vocabulary):
    """Save a vocabulary list to the database."""
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO study_sessions (language, topic, vocabulary)
        VALUES (?, ?, ?)
        """,
        (language, topic, vocabulary)
    )

    session_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return session_id


def save_quiz_result(session_id, score, total_questions):
    """Save a quiz score to the database."""
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO quiz_results (session_id, score, total_questions)
        VALUES (?, ?, ?)
        """,
        (session_id, score, total_questions)
    )

    connection.commit()
    connection.close()


def get_saved_vocabulary():
    """Retrieve all saved vocabulary sessions."""
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, language, topic, vocabulary, created_at
        FROM study_sessions
        ORDER BY id DESC
    """)

    sessions = cursor.fetchall()
    connection.close()

    return sessions


def get_quiz_results():
    """Retrieve all saved quiz results."""
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            study_sessions.language,
            study_sessions.topic,
            quiz_results.score,
            quiz_results.total_questions,
            quiz_results.created_at
        FROM quiz_results
        JOIN study_sessions
        ON quiz_results.session_id = study_sessions.id
        ORDER BY quiz_results.id DESC
    """)

    results = cursor.fetchall()
    connection.close()

    return results

    cursor.execute("""
        SELECT language, topic, score, total_questions, created_at
        FROM quiz_results
        JOIN study_sessions
        ON quiz_results.session_id = study_sessions.id
        ORDER BY quiz_results.id DESC
    """)

    results = cursor.fetchall()
    connection.close()

    return results
