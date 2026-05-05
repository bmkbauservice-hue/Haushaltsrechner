import sqlite3

def connect():
    return sqlite3.connect("haushalt.db")

def create_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ausgaben (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        datum TEXT,
        betrag REAL,
        kategorie TEXT,
        beschreibung TEXT
    )
    """)

    conn.commit()
    conn.close()