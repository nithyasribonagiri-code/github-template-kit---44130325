
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "study_planner.db"

# Create data folder if it doesn't exist
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Subjects table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            difficulty TEXT NOT NULL,
            exam_date TEXT NOT NULL
        )
    """)

    # Tasks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            activity TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def add_subject(name, difficulty, exam_date):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO subjects (name, difficulty, exam_date)
            VALUES (?, ?, ?)
        """, (name, difficulty, str(exam_date)))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_subjects():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, difficulty, exam_date
        FROM subjects
    """)

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "name": row[0],
            "difficulty": row[1],
            "exam_date": row[2]
        }
        for row in rows
    ]


def save_tasks(tasks):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM tasks")

    for task in tasks:
        cursor.execute("""
            INSERT INTO tasks (subject, activity, completed)
            VALUES (?, ?, ?)
        """, (
            task["Subject"],
            task["Activity"],
            int(task.get("Completed", False))
        ))

    conn.commit()
    conn.close()


def get_tasks():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT subject, activity, completed
        FROM tasks
    """)

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "Subject": row[0],
            "Activity": row[1],
            "Completed": bool(row[2])
        }
        for row in rows
    ]


# Initialize database tables
create_tables()
