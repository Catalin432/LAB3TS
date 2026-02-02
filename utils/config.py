import os
from datetime import datetime

BASE_URL = os.getenv("BASE_URL", "https://demoqa.com/books")
LOGIN_URL = os.getenv("LOGIN_URL", "https://demoqa.com/login")
API_URL = os.getenv("API_URL", "https://demoqa.com/BookStore/v1/Books")

DEFAULT_WAIT = int(os.getenv("WAIT", "20"))
HEADLESS = os.getenv("HEADLESS", "0").strip().lower() not in ("0", "false", "no")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")
SCREENSHOTS_DIR = os.path.join(REPORTS_DIR, "screenshots")

RUN_TS = datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_FILE = os.path.join(REPORTS_DIR, f"test_run_{RUN_TS}.log")
SUMMARY_FILE = os.path.join(REPORTS_DIR, f"summary_{RUN_TS}.txt")
DETAIL_FILE = os.path.join(REPORTS_DIR, f"details_{RUN_TS}.txt")
REPORT_FILE = os.path.join(REPORTS_DIR, f"raport_testare_{RUN_TS}.txt")
COMBINED_FILE = os.path.join(REPORTS_DIR, f"raport_complet_{RUN_TS}.txt")
