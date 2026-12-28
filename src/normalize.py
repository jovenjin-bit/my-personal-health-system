import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"


def load_latest_records(endpoint: str) -> list[dict]:
    ep_dir = RAW_DIR / endpoint
    if not ep_dir.exists():
        return []
    files = sorted(ep_dir.glob("*.json"))
    if not files:
        return []
    return json.loads(files[-1].read_text(encoding="utf-8"))


def build_daily_summary():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    sleep = pd.DataFrame(load_latest_records("daily_sleep"))
    readiness = pd.DataFrame(load_latest_records("daily_readiness"))
    activity = pd.DataFrame(load_latest_records("daily_activity"))

    dfs = []
    if not sleep.empty and "day" in sleep:
        dfs.append(sleep[["day", "score"]].rename(columns={"score": "sleep_score"}))
    if not readiness.empty and "day" in readiness:
        dfs.append(
            readiness[["day", "score", "temperature_deviation"]].rename(
                columns={"score": "readiness_score"}
            )
        )
    if not activity.empty and "day" in activity:
        dfs.append(
            activity[["day", "score", "steps", "active_calories"]].rename(
                columns={"score": "activity_score"}
            )
        )

    if not dfs:
        print("No data found to normalize.")
        return

    merged = dfs[0]
    for df in dfs[1:]:
        merged = merged.merge(df, on="day", how="outer")

    merged = merged.sort_values("day").drop_duplicates(subset=["day"], keep="last")
    out_path = PROCESSED_DIR / "daily_summary.csv"
    merged.to_csv(out_path, index=False)
    print(f"[OK] Saved summary -> {out_path} ({len(merged)} days)")


if __name__ == "__main__":
    build_daily_summary()
