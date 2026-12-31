"""Run from the repository root with python -m scripts.build_report."""
import json
import math
from pathlib import Path
from time import monotonic

import pandas as pd
import requests
from plotly.offline import get_plotlyjs

from .fetch_data import boundaries, download
from .analyze import summarize, compare

SITE = Path(__file__).resolve().parents[1] / "docs"


def build():
    started = monotonic()
    dates = boundaries(pd.Timestamp.now(tz="UTC"))
    weeks = []
    with requests.Session() as client:
        for i in range(12, 0, -1):
            start, end = dates[i-1:i+1]
            frame = download(client, start, end)
            week = summarize(frame, start, end)
            if week is None or (not weeks and not week["all_days"]):
                if weeks:
                    raise ValueError("Gap inside trend")
                continue
            weeks.insert(0, week)
    if len(weeks) < 2:
        raise ValueError("No consecutive comparison")
    last, prev = weeks[-1], weeks[-2]
    data = dict(updated=pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"),
                weeks=weeks, change=compare(last["total"], prev["total"]),
                delta=last["wind"] + last["mix"]["Solar"] - prev["wind"] - prev["mix"]["Solar"])
    save(data)
    print(json.dumps(data, indent=2), f"Elapsed {monotonic()-started:.1f}s")


def save(data):
    for w in data["weeks"]:
        if len(w["daily"]) != 7 or len(w["mix"]) != 10 or not math.isclose(sum(w["daily"]), w["total"]):
            raise ValueError("Incomplete report")
    payload = json.dumps(data, allow_nan=False)
    bundle = get_plotlyjs()
    html = (SITE / "index.html").read_text(encoding="utf8")
    for asset in ("app.js", "styles.css", "plotly.min.js", "data.js"):
        if asset not in html or (asset in ("app.js", "styles.css") and not (SITE / asset).stat().st_size):
            raise ValueError(asset)
    if len(bundle) < 1000000 or any(f'id="{key}"' not in html for key in ("mix", "daily", "trend")):
        raise ValueError("Missing charts")
    for name, body in [("plotly.min.js", bundle), ("data.js", "window.report=" + payload + ";")]:
        target = SITE / name
        tmp = target.with_suffix(".tmp")
        tmp.write_text(body, encoding="utf8")
        if tmp.read_text(encoding="utf8") != body:
            raise OSError(name)
        tmp.replace(target)


if __name__ == "__main__":
    build()
