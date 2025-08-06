import sqlite3
import json

def log_query(case_type, case_number, filing_year, response_data):
    conn = sqlite3.connect('db.sqlite3')
    c = conn.cursor()

    # Create table if it doesn't exist
    c.execute('''
        CREATE TABLE IF NOT EXISTS queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_type TEXT,
            case_number TEXT,
            filing_year TEXT,
            response TEXT
        )
    ''')

    # Insert new record
    c.execute('''
        INSERT INTO queries (case_type, case_number, filing_year, response)
        VALUES (?, ?, ?, ?)
    ''', (case_type, case_number, filing_year, json.dumps(response_data)))

    conn.commit()
    conn.close()
