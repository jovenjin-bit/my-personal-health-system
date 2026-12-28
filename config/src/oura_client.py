import os
import time
import requests

BASE_URL = "https://api.ouraring.com/v2/usercollection"


class OuraClient:
    def __init__(self, token: str | None = None):
        self.token = token or os.environ.get("OURA_PERSONAL_ACCESS_TOKEN")
        if not self.token:
            raise ValueError("Missing OURA_PERSONAL_ACCESS_TOKEN in environment.")
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {self.token}"})

    def fetch_all(self, endpoint: str, start_date: str, end_date: str) -> list[dict]:
        url = f"{BASE_URL}/{endpoint}"
        if endpoint == "heartrate":
            params = {
                "start_datetime": f"{start_date}T00:00:00Z",
                "end_datetime": f"{end_date}T23:59:59Z",
            }
        else:
            params = {"start_date": start_date, "end_date": end_date}

        results = []
        while True:
            resp = self.session.get(url, params=params, timeout=30)
            if resp.status_code == 429:
                time.sleep(5)
                continue
            resp.raise_for_status()
            payload = resp.json()
            results.extend(payload.get("data", []))

            next_token = payload.get("next_token")
            if not next_token:
                break
            params = {"next_token": next_token}

        return results
