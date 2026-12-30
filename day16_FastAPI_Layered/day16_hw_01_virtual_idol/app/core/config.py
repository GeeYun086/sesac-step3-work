from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = SERVICE_DIR / "data"
PROFILE_DIR = DATA_DIR / "profiles"
DB_PATH = SERVICE_DIR / "idol.db"
TOKEN_TTL_SECONDS = 60 * 60
