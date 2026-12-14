
import sqlite3
import json

from pathlib import Path
from datetime import datetime


# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "smartinvoice.db"

# Create data folder if it doesn't exist
DATA_DIR.mkdir(exist_ok=True)


def get_connection():
    """Create database connection."""

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create invoices table if it doesn't exist."""

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT,
                invoice_number TEXT,
                invoice_date TEXT,
                total_amount REAL,
                currency TEXT,
                payment_status TEXT,
                validation_status TEXT,
                invoice_data TEXT,
                created_at TEXT
            )
        """)

        conn.commit()


def find_duplicate_invoice(vendor_name, invoice_number):
    """Check whether the invoice already exists."""

    if not vendor_name or not invoice_number:
        return None

    with get_connection() as conn:

        cursor = conn.execute("""
            SELECT *
            FROM invoices
            WHERE LOWER(TRIM(vendor_name)) = LOWER(TRIM(?))
            AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
            ORDER BY id ASC
            LIMIT 1
        """, (vendor_name, invoice_number))

        row = cursor.fetchone()

        if row:
            return dict(row)

        return None


def save_invoice(data, validation_status="Pending"):
    """Save extracted invoice data into database."""

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO invoices (
                vendor_name,
                invoice_number,
                invoice_date,
                total_amount,
                currency,
                payment_status,
                validation_status,
                invoice_data,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("vendor_name"),
            data.get("invoice_number"),
            data.get("invoice_date"),
            data.get("total_amount"),
            data.get("currency"),
            data.get("payment_status"),
            validation_status,
            json.dumps(data),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()

        return cursor.lastrowid


def get_invoice_history():
    """Get all saved invoices."""

    with get_connection() as conn:

        cursor = conn.execute("""
            SELECT *
            FROM invoices
            ORDER BY id DESC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_invoice_by_id(invoice_id):
    """Get a specific invoice using its ID."""

    with get_connection() as conn:

        cursor = conn.execute("""
            SELECT *
            FROM invoices
            WHERE id = ?
        """, (invoice_id,))

        row = cursor.fetchone()

        if row:
            return dict(row)

        return None


def delete_invoice(invoice_id):
    """Delete an invoice from history."""

    with get_connection() as conn:

        conn.execute("""
            DELETE FROM invoices
            WHERE id = ?
        """, (invoice_id,))

        conn.commit()


# Initialize database when this module is imported
initialize_database()
