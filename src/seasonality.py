"""Price trends across Inside Airbnb snapshots (seasonality page).

Each snapshot in data/airbnb_clean.csv is one scrape of Barcelona listings
(e.g. listings_2026_06 = June 2026). Comparing them shows how asking prices
move through the year.

Quick test from the repo root:
    python src/seasonality.py
"""

from pathlib import Path

import pandas as pd

LISTINGS_PATH = Path(__file__).resolve().parents[1] / "data" / "airbnb_clean.csv"
CALENDAR_PATH = Path(__file__).resolve().parents[1] / "data" / "calendar_availability.csv"


def snapshot_label(snapshot: str) -> str:
    """'listings_2026_06' -> 'Jun 2026'."""
    try:
        return pd.to_datetime(snapshot.replace("listings_", ""), format="%Y_%m").strftime("%b %Y")
    except ValueError:
        return snapshot


def load_all_snapshots(path=LISTINGS_PATH) -> pd.DataFrame:
    """All listings from every snapshot, with a readable label and a sortable date."""
    df = pd.read_csv(path)
    df["snapshot_date"] = pd.to_datetime(
        df["snapshot"].str.replace("listings_", "", regex=False), format="%Y_%m", errors="coerce"
    )
    df["snapshot_label"] = df["snapshot"].map(snapshot_label)
    return df.dropna(subset=["price", "snapshot_date"])


def city_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Median price and listing count per snapshot for the whole city."""
    return (
        df.groupby(["snapshot_date", "snapshot_label"], as_index=False)
        .agg(listings=("price", "size"), median_price=("price", "median"))
        .sort_values("snapshot_date", ignore_index=True)
    )


def district_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Median price per district per snapshot (long format, for a line chart)."""
    return (
        df.groupby(["district", "snapshot_date", "snapshot_label"], as_index=False)
        .agg(median_price=("price", "median"), listings=("price", "size"))
        .sort_values(["district", "snapshot_date"], ignore_index=True)
    )


def district_change(df: pd.DataFrame) -> pd.DataFrame:
    """Median price in the oldest vs newest snapshot per district, and the % change."""
    dates = sorted(df["snapshot_date"].unique())
    oldest, newest = dates[0], dates[-1]
    medians = df[df["snapshot_date"].isin([oldest, newest])].pivot_table(
        index="district", columns="snapshot_date", values="price", aggfunc="median"
    )
    out = pd.DataFrame({
        "district": medians.index,
        "oldest_median": medians[oldest].values,
        "newest_median": medians[newest].values,
    })
    out["change_pct"] = (out["newest_median"] / out["oldest_median"] - 1) * 100
    return out.sort_values("change_pct", ascending=False, ignore_index=True)


def same_listing_change(df: pd.DataFrame) -> dict:
    """Price change for the SAME listings (matched by id) between oldest and newest snapshot.

    This removes the effect of listings joining or leaving Airbnb, so it shows
    how hosts changed their own prices.
    """
    dates = sorted(df["snapshot_date"].unique())
    oldest = df[df["snapshot_date"] == dates[0]][["id", "price"]]
    newest = df[df["snapshot_date"] == dates[-1]][["id", "price"]]
    both = oldest.merge(newest, on="id", suffixes=("_old", "_new"))
    if both.empty:
        return {"listings_in_both": 0, "median_change_pct": None, "share_raised_pct": None}
    change = (both["price_new"] / both["price_old"] - 1) * 100
    return {
        "listings_in_both": len(both),
        "median_change_pct": float(change.median()),
        "share_raised_pct": float((both["price_new"] > both["price_old"]).mean() * 100),
    }


def load_calendar(path=CALENDAR_PATH) -> pd.DataFrame:
    """Monthly calendar stats built by src/calendar_stats.py (empty if the file is missing)."""
    if not Path(path).exists():
        return pd.DataFrame()
    return pd.read_csv(path, parse_dates=["month"])


def monthly_unavailable(cal: pd.DataFrame, by_district: bool = False) -> pd.DataFrame:
    """Share of nights already booked or blocked, per month (optionally per district)."""
    keys = ["month", "district"] if by_district else ["month"]
    out = cal.groupby(keys, as_index=False)[["unavailable_nights", "nights"]].sum()
    out["unavailable_pct"] = out["unavailable_nights"] / out["nights"] * 100
    out["month_label"] = out["month"].dt.strftime("%b %Y")
    return out


def next_30_days_unavailable(cal: pd.DataFrame) -> float:
    """% of nights in the 30 days after the scrape that were booked or blocked."""
    return float(cal["next_30_unavailable"].sum() / cal["next_30_nights"].sum() * 100)


if __name__ == "__main__":
    data = load_all_snapshots()
    print(city_trend(data).to_string(index=False))
    if data["snapshot"].nunique() > 1:
        print(district_change(data).round(1).to_string(index=False))
        print(same_listing_change(data))
    else:
        print("Only one snapshot: add older files to data/raw/ and rerun src/clean_airbnb.py")
