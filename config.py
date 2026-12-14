import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_PATH = Path(os.getenv("DATABASE_PATH", str(DATA_DIR / "app.db")))
APP_SECRET = os.getenv("APP_SECRET", "change-this-development-secret")
TOKEN_TTL_SECONDS = 60 * 60 * 8
