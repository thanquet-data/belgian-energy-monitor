"""Fetch one bounded export per Belgian calendar week."""
import os
import time
from io import BytesIO

import pandas as pd
import requests

URL = "https://opendata.elia.be/api/explore/v2.1/catalog/datasets/ods201"
ZONE = "Europe/Brussels"
FIELDS = {"datetime", "resolutioncode", "fueltypepublication", "fueltypeentsoe", "generatedpower"}


def get(session, path, **params):
    for attempt in range(3):
        try:
            response = session.get(URL + path, params=params,
                                   timeout=(10, float(os.getenv("ELIA_TIMEOUT", "90"))))
            response.raise_for_status()
            return response
        except requests.RequestException as error:
            status = error.response.status_code if error.response is not None else 0
            if attempt == 2 or (400 <= status < 500 and status not in (408, 429)):
                raise
            time.sleep(2 ** (attempt + 1))


def download(session, start, end):
    a, b = [t.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for t in (start, end)]
    where = f"datetime >= date'{a}' and datetime < date'{b}'"
    count = get(session, "/records", where=where, limit=1).json()["total_count"]
    if type(count) is not int or count < 0:
        raise ValueError("Invalid total_count")
    if not count:
        raise ValueError(f"No records for {start}")
    body = get(session, "/exports/csv", where=where, limit=-1, timezone="UTC").content
    frame = pd.read_csv(BytesIO(body), sep=";", encoding="utf-8-sig")
    if set(frame.columns) != FIELDS or len(frame) != count:
        raise ValueError(f"Expected {count}, received {len(frame)} with {list(frame)}")
    print(start.date(), count, flush=True)
    return frame


def boundaries(now):
    today = now.tz_convert(ZONE).normalize()
    monday = today - pd.DateOffset(days=today.weekday())
    return pd.date_range(end=monday, periods=13, freq="W-MON")


if __name__ == "__main__":
    dates = boundaries(pd.Timestamp.now(tz="UTC"))
    with requests.Session() as client:
        print(download(client, *dates[-2:]).head().to_string())
