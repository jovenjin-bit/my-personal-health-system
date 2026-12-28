import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

from oura_client import OuraClient

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "endpoints.json"
RAW_DIR = ROOT / "data" / "raw"


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Fetch personal Oura API v2 data.")
    parser.add_argument("--days", type=int, default=7, help="Number of recent days to fetch")
    args = parser.parse_args()

    end_date = datetime.now(timezone.utc).date()
    start_date = end_date - timedelta(days=args.days)
    endpoints = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    client = OuraClient()
    for ep in endpoints:
        data = client.fetch_all(ep, start_date.isoformat(), end_date.isoformat())
        out_dir = RAW_DIR / ep
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"{end_date.isoformat()}.json"
        out_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] {ep}: saved {len(data)} records -> {out_file}")


if __name__ == "__main__":
    main()
