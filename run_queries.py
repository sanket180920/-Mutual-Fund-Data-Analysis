
"""
SQL Query Execution Script
Project: Mutual Fund Data Analysis
Company: Bluestock Fintech Pvt Ltd

Executes SQL queries from sql/queries.sql
and displays the results.
"""

import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "bluestock_mf.db"
SQL_FILE = BASE_DIR / "sql" / "queries.sql"

engine = create_engine(
    f"sqlite:///{DB_PATH.as_posix()}"
)


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. READ SQL SCRIPT
# --------------------------------------------------

def read_sql_script():
    """Read SQL queries from the SQL file."""

    if not SQL_FILE.exists():
        raise FileNotFoundError(
            f"SQL query file not found: {SQL_FILE}"
        )

    sql_script = SQL_FILE.read_text(encoding="utf-8")

    if not sql_script.strip():
        raise ValueError("SQL query file is empty.")

    return sql_script


# --------------------------------------------------
# 4. SPLIT SQL QUERIES
# --------------------------------------------------

def split_queries(sql_script):
    """Split a simple SQL script into individual queries."""

    queries = [
        query.strip()
        for query in sql_script.split(";")
        if query.strip()
    ]

    logger.info("Total SQL queries found: %d", len(queries))

    return queries


# --------------------------------------------------
# 5. EXECUTE SQL QUERIES
# --------------------------------------------------

def execute_queries(queries):
    """Execute queries and display their results."""

    successful = 0
    failed = 0

    for index, query in enumerate(queries, start=1):

        logger.info("=" * 60)
        logger.info("QUERY %d RESULT", index)
        logger.info("=" * 60)

        try:
            result = pd.read_sql_query(
                query,
                engine
            )

            if result.empty:
                logger.info("Query executed successfully. No records found.")
            else:
                print(result.to_string(index=False))

            successful += 1

        except Exception:
            logger.exception("Query %d execution failed.", index)
            failed += 1

    return successful, failed


# --------------------------------------------------
# 6. MAIN FUNCTION
# --------------------------------------------------

def main():
    """Run the complete SQL query execution process."""

    try:
        logger.info("SQL QUERY EXECUTION STARTED")

        if not DB_PATH.exists():
            raise FileNotFoundError(
                f"Database not found: {DB_PATH}"
            )

        sql_script = read_sql_script()

        queries = split_queries(sql_script)

        if not queries:
            logger.warning("No SQL queries available.")
            return

        successful, failed = execute_queries(queries)

        logger.info("=" * 60)
        logger.info("SQL EXECUTION SUMMARY")
        logger.info("Successful Queries: %d", successful)
        logger.info("Failed Queries: %d", failed)
        logger.info("SQL QUERY EXECUTION COMPLETED")
        logger.info("=" * 60)

    except Exception:
        logger.exception("SQL query execution process failed.")
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
