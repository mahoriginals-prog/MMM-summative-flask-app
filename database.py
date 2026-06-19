import sqlite3

DATABASE_NAME = 'users.db'

def get_db_connection():
    """
    Creates and returns a connection to the SQLite database.
    row_factory allows accessing columns by name (e.g. user['email'])
    instead of by index, making the code more readable.
    """
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_users_table():
    """
    Creates the users table if it does not already exist.
    Runs once when the application starts.
    """
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            bio TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()