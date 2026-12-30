
import sqlite3
from datetime import datetime


class FuelDatabase:

    def __init__(self, db_path):
        self.db_path = db_path
        self.create_tables()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def create_tables(self):

        with self.connect() as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value REAL NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS fuel_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    current_km REAL NOT NULL,
                    mode TEXT NOT NULL,
                    input_value REAL NOT NULL,
                    litres REAL NOT NULL,
                    distance REAL NOT NULL,
                    next_refuel_km REAL NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            defaults = {
                "current_km": 5550,
                "petrol_price": 110,
                "mileage": 40,
                "next_refuel_km": 0
            }

            for key, value in defaults.items():
                conn.execute(
                    "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                    (key, value)
                )

    def get_settings(self):

        with self.connect() as conn:
            rows = conn.execute(
                "SELECT key, value FROM settings"
            ).fetchall()

        return dict(rows)

    def update_setting(self, key, value):

        with self.connect() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO settings (key, value)
                VALUES (?, ?)
            """, (key, value))

    def add_history(self, current_km, mode, input_value, result):

        with self.connect() as conn:

            conn.execute("""
                INSERT INTO fuel_history (
                    current_km,
                    mode,
                    input_value,
                    litres,
                    distance,
                    next_refuel_km,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                current_km,
                mode,
                input_value,
                result["litres"],
                result["distance"],
                result["next_refuel_km"],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

    def get_history(self):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT * FROM fuel_history
                ORDER BY id DESC
            """).fetchall()

        return rows
