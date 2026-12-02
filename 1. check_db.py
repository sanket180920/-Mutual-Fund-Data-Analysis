
"""
Database Inspection Script
Project: Mutual Fund Data Analysis
Company: Bluestock Fintech Pvt Ltd

Displays all tables available in the SQLite database.
"""

import logging
import sqlite3
from pathlib import Path


# --------------------------------------------------
# 1. DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "bluestock_mf.db"


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. DATABASE INSPECTION
# --------------------------------------------------

def check_database():
    """Display all tables present in the database."""

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    connection = None

    try:
        connection = sqlite3.connect(DB_PATH)
        cursor = connection.cursor()

        logger.info("Database connection successful.")

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """)

        tables = cursor.fetchall()

        logger.info("=" * 50)
        logger.info("DATABASE TABLES")
        logger.info("=" * 50)

        if not tables:
            logger.warning("No tables found in the database.")
            return

        for index, table in enumerate(tables, start=1):
            logger.info("%d. %s", index, table[0])

        logger.info("Total Tables Found: %d", len(tables))

    finally:
        if connection:
            connection.close()
            logger.info("Database connection closed.")


# --------------------------------------------------
# 4. MAIN FUNCTION
# --------------------------------------------------

def main():
    """Run database inspection."""

    try:
        check_database()
        logger.info("DATABASE INSPECTION COMPLETED.")

    except Exception:
        logger.exception("Database inspection failed.")
        raise


if __name__ == "__main__":
    main()
