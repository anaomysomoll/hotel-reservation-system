"""MySQL connection factory; credentials stay in the existing .env."""
import os
from contextlib import contextmanager
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "hotel_reservation_system"),
    )

@contextmanager
def db(write=False):
    connection = get_connection()
    cursor = None
    try:
        if write:
            # Room rows are locked before checking for overlapping bookings.
            connection.start_transaction(isolation_level="READ COMMITTED")
        cursor = connection.cursor(dictionary=True)
        yield cursor
        if write:
            connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()

if __name__ == "__main__":
    with db() as cursor:
        cursor.execute("SELECT COUNT(*) AS total FROM Room")
        print("Database connected successfully!")
        print("Total rooms:", cursor.fetchone()["total"])
