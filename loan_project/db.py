import sqlite3

# Connect to DB (creates if not exists)
conn = sqlite3.connect("loan.db")
c = conn.cursor()

# -------- USERS TABLE --------
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# -------- TRANSACTIONS TABLE --------
c.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    income REAL,
    loan_amount REAL,
    result TEXT
)
""")

# -------- INSERT DEFAULT USER (SAFE) --------
c.execute("SELECT * FROM users WHERE username='admin'")
if not c.fetchone():
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "1234"))

conn.commit()
conn.close()

print("✅ Database created successfully!")