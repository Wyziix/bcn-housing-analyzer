"""Build monthly availability stats from the Inside Airbnb calendar file.

The calendar lists every listing's availability for each night of the next
12 months, as seen on the scrape date. We aggregate it per month, district and
room type so the app only needs a small CSV (the raw file has ~5.5M rows).

Run from the repo root (raw file is gitignored):
    python src/calendar_stats.py
"""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_CALENDAR = BASE_DIR / "data" / "raw" / "calendar_2026_09.csv.gz"
LISTINGS_PATH = BASE_DIR / "data" / "airbnb_clean.csv"
OUTPUT_PATH = BASE_DIR / "data" / "calendar_availability.csv"


def build(raw_path=RAW_CALENDAR, listings_path=LISTINGS_PATH) -> pd.DataFrame:
    cal = pd.read_csv(raw_path, usecols=["listing_id", "date", "available"])
    cal["date"] = pd.to_datetime(cal["date"])
    cal["unavailable"] = cal["available"].eq("f")  # booked OR blocked by the host

    # Keep only the listings that survived our cleaning (same districts/room types)
    listings = pd.read_csv(listings_path)
    latest = sorted(listings["snapshot"].unique())[-1]
    listings = listings[listings["snapshot"] == latest][["id", "district", "room_type"]]
    cal = cal.merge(listings.rename(columns={"id": "listing_id"}), on="listing_id")

    scrape_date = cal["date"].min()
    cal["month"] = cal["date"].dt.to_period("M").dt.to_timestamp()
    cal["next_30_days"] = cal["date"] < scrape_date + pd.Timedelta(days=30)

    out = (
        cal.groupby(["month", "district", "room_type"], as_index=False)
        .agg(nights=("unavailable", "size"),
             unavailable_nights=("unavailable", "sum"),
             next_30_nights=("next_30_days", "sum"),
             next_30_unavailable=("unavailable", lambda s: (s & cal.loc[s.index, "next_30_days"]).sum()))
    )
    out["scrape_date"] = scrape_date.date().isoformat()
    return out


if __name__ == "__main__":
    stats = build()
    stats.to_csv(OUTPUT_PATH, index=False)
    city = stats.groupby("month")[["unavailable_nights", "nights"]].sum()
    print((city["unavailable_nights"] / city["nights"] * 100).round(1).to_string())
    n30 = stats["next_30_unavailable"].sum() / stats["next_30_nights"].sum() * 100
    print(f"Next 30 days unavailable: {n30:.1f}%  ->  {OUTPUT_PATH} ({len(stats)} rows)")
