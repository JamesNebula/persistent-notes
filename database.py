import sqlite3

DB_PATH = 'notes.db'

def init_db():
    with sqlite3.connect(DB_PATH) as con:

        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT DEFAULT '',
                is_complete BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def get_db():
    # Returns a fresh connection with dict-like row access
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con
    