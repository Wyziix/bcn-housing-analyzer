"""Seasonality page: how Barcelona Airbnb prices change between snapshots."""

import altair as alt
import streamlit as st

from src.seasonality import (
    city_trend,
    district_change,
    district_trend,
    load_all_snapshots,
    same_listing_change,
)

st.set_page_config(page_title="Seasonality", layout="wide")
st.title("Seasonality")
st.caption(
    "Inside Airbnb records each listing's price at the time of each scrape, "
    "so this shows how asking prices move between snapshots: a trend, not exact seasonal rates."
)


@st.cache_data
def get_data():
    return load_all_snapshots()


data = get_data()

room_types = sorted(data["room_type"].unique())
with st.sidebar:
    st.header("Filters")
    selected_rooms = st.multiselect(
        "Listing type", room_types,
        default=["Entire home/apt"] if "Entire home/apt" in room_types else room_types,
    )
data = data[data["room_type"].isin(selected_rooms)]

if data.empty:
    st.warning("No listings match this filter.")
    st.stop()

trend = city_trend(data)

if len(trend) < 2:
    only = trend.iloc[0]
    st.info(
        f"The dataset currently has one snapshot ({only['snapshot_label']}, "
        f"{int(only['listings']):,} listings, median €{only['median_price']:.0f}/night). "
        "Add older Inside Airbnb snapshots to compare prices over time."
    )
    st.stop()

# --- KPIs ---
first, last = trend.iloc[0], trend.iloc[-1]
same = same_listing_change(data)
k1, k2, k3 = st.columns(3)
k1.metric(
    f"Median price, {last['snapshot_label']}",
    f"€{last['median_price']:.0f}",
    f"{(last['median_price'] / first['median_price'] - 1) * 100:+.1f}% vs {first['snapshot_label']}",
)
k2.metric("Snapshots compared", f"{len(trend)}", f"{first['snapshot_label']} → {last['snapshot_label']}")
if same["listings_in_both"]:
    k3.metric(
        "Same listings, median change",
        f"{same['median_change_pct']:+.1f}%",
        f"{same['listings_in_both']:,} listings in both · {same['share_raised_pct']:.0f}% raised prices",
        delta_color="off",
    )

# --- CITY TREND ---
st.subheader("Median nightly price, whole city")
city_chart = alt.Chart(trend).mark_line(point=True).encode(
    x=alt.X("snapshot_date:T", title="Snapshot", axis=alt.Axis(format="%b %Y")),
    y=alt.Y("median_price:Q", title="Median price (€/night)", scale=alt.Scale(zero=False)),
    tooltip=[
        alt.Tooltip("snapshot_label:N", title="Snapshot"),
        alt.Tooltip("median_price:Q", title="€/night", format=".0f"),
        alt.Tooltip("listings:Q", title="Listings", format=","),
    ],
)
st.altair_chart(city_chart)

# --- DISTRICT TREND ---
st.subheader("By district")
districts = sorted(data["district"].unique())
chosen = st.multiselect(
    "Districts to compare", districts,
    default=[d for d in ["Eixample", "Ciutat Vella", "Gràcia"] if d in districts] or districts[:3],
)
by_district = district_trend(data)
by_district = by_district[by_district["district"].isin(chosen)]
if not by_district.empty:
    district_chart = alt.Chart(by_district).mark_line(point=True).encode(
        x=alt.X("snapshot_date:T", title="Snapshot", axis=alt.Axis(format="%b %Y")),
        y=alt.Y("median_price:Q", title="Median price (€/night)", scale=alt.Scale(zero=False)),
        color=alt.Color("district:N", title="District"),
        tooltip=["district", "snapshot_label",
                 alt.Tooltip("median_price:Q", title="€/night", format=".0f")],
    )
    st.altair_chart(district_chart)

st.subheader(f"Change per district, {first['snapshot_label']} → {last['snapshot_label']}")
st.dataframe(
    district_change(data),
    hide_index=True,
    column_config={
        "district": "District",
        "oldest_median": st.column_config.NumberColumn(f"{first['snapshot_label']} (€/night)", format="%.0f"),
        "newest_median": st.column_config.NumberColumn(f"{last['snapshot_label']} (€/night)", format="%.0f"),
        "change_pct": st.column_config.NumberColumn("Change (%)", format="%+.1f"),
    },
)
