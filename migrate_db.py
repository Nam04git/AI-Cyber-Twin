import sqlite3

conn = sqlite3.connect("cyber.db")
cursor = conn.cursor()

new_columns = [
    ("public_wifi", "TEXT"),
    ("password_reuse", "TEXT"),
    ("mfa", "TEXT"),
    ("phishing_emails", "INTEGER"),
    ("device", "TEXT")
]

cursor.execute("PRAGMA table_info(profiles)")
existing_columns = [column[1] for column in cursor.fetchall()]

for column_name, column_type in new_columns:
    if column_name not in existing_columns:
        cursor.execute(
            f"ALTER TABLE profiles ADD COLUMN {column_name} {column_type}"
        )
        print(f"Added column: {column_name}")
    else:
        print(f"Column already exists: {column_name}")

conn.commit()
conn.close()

print("Database migration completed successfully!")