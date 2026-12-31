import sqlite3

conn = sqlite3.connect("cyber.db")
cursor = conn.cursor()

# Delete old history table
cursor.execute("DROP TABLE IF EXISTS history")

# Create new history table
cursor.execute("""
CREATE TABLE history(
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

conn.commit()
conn.close()

print("History table recreated successfully!")