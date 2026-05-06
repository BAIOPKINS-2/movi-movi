import argparse
from pathlib import Path

from utils.db import get_db
import seed_data


BASE_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = BASE_DIR / "schema.sql"


def reset_database(seed=True):
    conn = get_db()
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()

    if seed:
        seed_data.main()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Initialize Movitae database")
    parser.add_argument("--no-seed", action="store_true", help="Create schema without seeding demo data")
    args = parser.parse_args()

    reset_database(seed=not args.no_seed)
    print("Database initialized")
