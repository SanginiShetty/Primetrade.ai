from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
PROJECT_DIR = ROOT / "trading_bot"

sys.path.insert(0, str(PROJECT_DIR))

from app import app as application  # noqa: E402


app = application
