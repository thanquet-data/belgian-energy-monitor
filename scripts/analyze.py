"""Validate the full interval grid before aggregating reported readings."""
import math
import pandas as pd

PAIRS = {
    "Biomass": "Biofuels", "Energy Storage": "Energy Storage",
    "Fossil Gas": "Natural Gas", "Fossil Oil": "Other Fossil Fuels",
    "Hydro Pumped Storage": "Water", "Hydro Run-of-river and poundage": "Water",
    "Nuclear": "Nuclear", "Other": "Other", "Waste": "Other",
    "Solar": "Solar", "Wind Offshore": "Wind Offshore", "Wind Onshore": "Wind Onshore"
}
SPARSE = ["Wind Offshore", "Hydro Pumped Storage"]


def summarize(frame, start, end):
    ticks = pd.date_range(start, end, freq="15min", inclusive="left")
    if not frame.resolutioncode.eq("PT15M").fillna(False).all():
        raise ValueError("Unexpected duration")
    if not frame.fueltypeentsoe.map(PAIRS).eq(frame.fueltypepublication).fillna(False).all():
        raise ValueError("Unknown Elia / ENTSO-E pair")
    if frame.fueltypeentsoe.isna().any() or frame.fueltypepublication.isna().any():
        raise ValueError("Missing classification")
    if not frame.datetime.str.contains(r"(?:Z|[+-]\d\d:\d\d)$", regex=True).all():
        raise ValueError("Missing UTC offset")
    ts = pd.to_datetime(frame.datetime, utc=True).dt.tz_convert(start.tz)
    power = pd.to_numeric(frame.generatedpower)
    if ts.isna().any() or not ts.isin(ticks).all() or not power.dropna().between(0, math.inf, inclusive="left").all():
        raise ValueError("Invalid timestamp or power")
    # pivot raises for duplicate keys, including duplicates with null power.
    grid = frame.assign(time=ts, mw=power).pivot(index="time", columns="fueltypeentsoe", values="mw")
    missing = len(ticks) * len(PAIRS) - len(frame)
    if missing or grid.drop(columns=SPARSE, errors="ignore").isna().any().any():
        print(start, "incomplete grid or core series", missing, "missing rows")
        return None
    if grid.count().eq(0).any():
        print(start, "entire source week absent")
        return None
    daily = (grid * 0.25 / 1000).resample("D").sum(min_count=1)
    mix = daily.sum().groupby(PAIRS).sum().to_dict()
    total = sum(mix.values())
    wind = mix["Wind Onshore"] + mix["Wind Offshore"]
    if total <= 0 or not math.isclose(total, math.fsum(power.dropna()) / 4000):
        raise ValueError("Invalid energy balance")
    return dict(start=str(start.date()), end=str((end - pd.Timedelta(minutes=15)).date()),
                all_days=bool(daily.notna().all().all()),
                rows=len(frame), intervals=len(ticks), readings=int(power.count()),
                gaps={k: int(grid[k].isna().sum()) for k in SPARSE},
                core=float(daily.drop(columns=SPARSE).sum().sum()),
                daily=daily.sum(axis=1).tolist(), mix=mix, total=total, wind=wind,
                share=100 * (wind + mix["Solar"]) / total)


def compare(current, previous):
    return 100 * (current / previous - 1) if previous else None
