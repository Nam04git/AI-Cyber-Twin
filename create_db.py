import sqlite3

try:
    conn = sqlite3.connect("cyber.db", timeout=30)
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    # PROFILES TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS profiles(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        age INTEGER,
        job TEXT,
        hours INTEGER,
        activity TEXT,
        public_wifi TEXT,
        password_reuse TEXT,
        mfa TEXT,
        phishing_emails INTEGER,
        device TEXT
    )
    """)

    # HISTORY TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        age INTEGER,
        job TEXT,
        hours INTEGER,
        activity TEXT,
        risk_score INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # AI CHAT HISTORY TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_chat_history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        answer TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()

    print("Database Connected Successfully!")

except Exception as e:
    print("Error:", e)

finally:
    conn.close()