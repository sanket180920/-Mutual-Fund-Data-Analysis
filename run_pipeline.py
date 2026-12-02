
"""
Bluestock Mutual Fund Data Analysis
-----------------------------------
Runs the complete data analysis pipeline.
"""

import logging
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

SCRIPTS = [
    "clean_data.py",
    "load_data.py",
    "verify_data.py",
    "run_queries.py",
    "charts.py",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def run_script(script_name):
    """Execute one Python script and stop if it fails."""

    script_path = PROJECT_DIR / script_name

    if not script_path.exists():
        raise FileNotFoundError(f"Script not found: {script_path}")

    logger.info("Starting: %s", script_name)

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_DIR,
        check=True,
    )

    logger.info("Completed: %s", script_name)


def main():
    """Run all project pipeline scripts in sequence."""

    logger.info("=" * 55)
    logger.info("BLUESTOCK MUTUAL FUND DATA ANALYSIS PIPELINE")
    logger.info("=" * 55)

    try:
        for script in SCRIPTS:
            run_script(script)

        logger.info("ALL PIPELINE STEPS COMPLETED SUCCESSFULLY.")

    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        logger.error("PIPELINE FAILED: %s", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
