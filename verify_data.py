
"""
Database Verification Script
Project: Mutual Fund Data Analysis
Company: Bluestock Fintech Pvt Ltd

Checks:
1. Database connection
2. Table existence
3. Record counts
4. Missing values
5. Duplicate records in important tables
"""

import logging
import sqlite3
from pathlib import Path


# --------------------------------------------------
# 1. DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "bluestock_mf.db"

TABLES = [
    "dim_fund",
    "dim_date",
    "fact_nav",
    "fact_transactions",
    "fact_performance",
    "fact_aum"
]


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. DATABASE CONNECTION
# --------------------------------------------------

def connect_database():
    """Connect to the SQLite database."""

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    return sqlite3.connect(DB_PATH)


# --------------------------------------------------
# 4. VERIFY TABLES
# --------------------------------------------------

def verify_tables(cursor):
    """Check whether all required tables exist."""

    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )

    existing_tables = {
        row[0] for row in cursor.fetchall()
    }

    logger.info("TABLE EXISTENCE CHECK")

    for table in TABLES:

        if table in existing_tables:
            logger.info("%s: EXISTS", table)
        else:
            logger.error("%s: MISSING", table)

    return existing_tables


# --------------------------------------------------
# 5. RECORD COUNT VERIFICATION
# --------------------------------------------------

def verify_record_counts(cursor, existing_tables):
    """Display record counts for all required tables."""

    logger.info("=" * 50)
    logger.info("DATABASE RECORD COUNTS")
    logger.info("=" * 50)

    for table in TABLES:

        if table not in existing_tables:
            continue

        cursor.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        )

        count = cursor.fetchone()[0]

        logger.info("%s: %d records", table, count)

        if count == 0:
            logger.warning("%s is empty.", table)


# --------------------------------------------------
# 6. MISSING VALUE CHECK
# --------------------------------------------------

def verify_missing_values(cursor, existing_tables):
    """Check missing values in important database columns."""

    logger.info("=" * 50)
    logger.info("MISSING VALUE CHECK")
    logger.info("=" * 50)

    columns_to_check = {
        "dim_fund": ["amfi_code", "scheme_name"],
        "dim_date": ["date_id", "full_date"],
        "fact_nav": ["amfi_code", "date_id", "nav"],
        "fact_performance": ["amfi_code"],
        "fact_aum": ["date_id", "fund_house"]
    }

    for table, columns in columns_to_check.items():

        if table not in existing_tables:
            continue

        for column in columns:

            cursor.execute(
                f'SELECT COUNT(*) FROM "{table}" '
                f'WHERE "{column}" IS NULL'
            )

            missing_count = cursor.fetchone()[0]

            logger.info(
                "%s.%s: %d missing values",
                table,
                column,
                missing_count
            )


# --------------------------------------------------
# 7. DUPLICATE CHECK
# --------------------------------------------------

def verify_duplicates(cursor, existing_tables):
    """Check duplicate records using expected key columns."""

    logger.info("=" * 50)
    logger.info("DUPLICATE RECORD CHECK")
    logger.info("=" * 50)

    duplicate_checks = {
        "dim_fund": ["amfi_code"],
        "dim_date": ["date_id"],
        "fact_performance": ["amfi_code"]
    }

    for table, columns in duplicate_checks.items():

        if table not in existing_tables:
            continue

        group_columns = ", ".join(
            f'"{column}"' for column in columns
        )

        query = (
            f'SELECT COUNT(*) FROM ('
            f'SELECT {group_columns} '
            f'FROM "{table}" '
            f'GROUP BY {group_columns} '
            f'HAVING COUNT(*) > 1)'
        )

        cursor.execute(query)
        duplicate_count = cursor.fetchone()[0]

        logger.info(
            "%s: %d duplicate key groups",
            table,
            duplicate_count
        )


# --------------------------------------------------
# 8. MAIN FUNCTION
# --------------------------------------------------

def main():
    """Run all database verification checks."""

    logger.info("=" * 50)
    logger.info("DATABASE VERIFICATION STARTED")
    logger.info("=" * 50)

    connection = None

    try:
        connection = connect_database()
        cursor = connection.cursor()

        logger.info("Database connection successful.")

        existing_tables = verify_tables(cursor)

        verify_record_counts(cursor, existing_tables)

        verify_missing_values(cursor, existing_tables)

        verify_duplicates(cursor, existing_tables)

        logger.info("=" * 50)
        logger.info("DATABASE VERIFICATION COMPLETED")
        logger.info("=" * 50)

    except Exception:
        logger.exception("Database verification failed.")
        raise

    finally:
        if connection:
            connection.close()
            logger.info("Database connection closed.")


if __name__ == "__main__":
    main()
