"""AI-Ready Task Manager API."""

from pathlib import Path

from dotenv import load_dotenv

# This file runs before every other module of the package, so .env is always
# loaded before database.py and auth.py read their settings.
# Variables that are already set in the environment are not replaced.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
