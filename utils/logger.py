import logging
import os
import sys
from datetime import datetime

from utils import config


_EMOJI = {
    "start": "🚀",
    "step": "✅",
    "info": "ℹ️",
    "warn": "⚠️",
    "error": "❌",
    "pass": "🟢",
    "fail": "🔴",
    "skip": "🟡",
}


def ensure_reports_dirs():
    os.makedirs(config.REPORTS_DIR, exist_ok=True)
    os.makedirs(config.SCREENSHOTS_DIR, exist_ok=True)


def get_logger():
    ensure_reports_dirs()
    logger = logging.getLogger("demoqa_tests")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    file_handler = logging.FileHandler(config.LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.propagate = False
    return logger


def log_console(message, kind="info"):
    emoji = _EMOJI.get(kind, "ℹ️")
    text = f"{emoji} {message}"
    try:
        print(text)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "utf-8"
        safe = text.encode(encoding, errors="replace").decode(encoding, errors="replace")
        print(safe)


def log_info(message):
    logger = get_logger()
    logger.info(message)
    log_console(message, "info")


def log_step(message):
    logger = get_logger()
    logger.info(message)
    log_console(message, "step")


def log_start(message):
    logger = get_logger()
    logger.info(message)
    log_console(message, "start")


def log_pass(message):
    logger = get_logger()
    logger.info(message)
    log_console(message, "pass")


def log_fail(message):
    logger = get_logger()
    logger.error(message)
    log_console(message, "fail")


def log_skip(message):
    logger = get_logger()
    logger.warning(message)
    log_console(message, "skip")


def log_error(message):
    logger = get_logger()
    logger.error(message)
    log_console(message, "error")
