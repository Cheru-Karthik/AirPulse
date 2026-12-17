"""Time-lapse map: step through historical neighbourhood AQI hour by hour."""
import time

import pandas as pd
import pydeck as pdk
import streamlit as st

from alert_system import get_category
from ui import AQI_COLORS, ROOT, apply_theme, loading

st.set_page_config(page_title="Timelapse · AirPulse", page_icon="🕒", layout="wide")

apply_theme(__file__)


def hex_rgb(value):
    value = value.lstrip("#")
    return [int(value[i:i + 2], 16) for i in (0, 2, 4)]


@st.cache_data(show_spinner=False)
def load_frames(days):
    """Reads data/historical_neighborhood_aqi.csv (built by modules.historical_neighborhood_aqi)."""
    aqi = pd.read_csv(ROOT / "data" / "historical_neighborhood_aqi.csv", encoding="utf-8-sig",
                      usecols=["zone_id", "zone_name", "timestamp_utc", "aqi", "status"], low_memory=False)
    aqi["zone_id"] = aqi["zone_id"].astype(str).str.strip()
    aqi["time"] = pd.to_datetime(aqi["timestamp_utc"], utc=True, errors="coerce")
    aqi["aqi"] = pd.to_numeric(aqi["aqi"], errors="coerce")
    aqi = aqi[aqi["time"].notna() & aqi["aqi"].notna()
              & aqi["status"].astype(str).str.casefold().eq("valid")]
    aqi = aqi[aqi["time"] >= aqi["time"].max() - pd.Timedelta(days=days)].copy()
    aqi["hour"] = aqi["time"].dt.floor("h")
    aqi = aqi.drop_duplicates(["zone_id", "hour"], keep="last")

    zones = pd.read_csv(ROOT / "data" / "neighborhoods.csv", encoding="utf-8-sig")
    zones.columns = zones.columns.astype(str).str.strip().str.lower()
    zones["zone_id"] = zones["zone_id"].astype(str).str.strip()
    zones["lat"] = pd.to_numeric(zones["latitude"], errors="coerce")
    zones["lon"] = pd.to_numeric(zones["longitude"], errors="coerce")
    zones = zones.dropna(subset=["lat", "lon"])[["zone_id", "lat", "lon"]]

    data = aqi.merge(zones, on="zone_id", how="inner")
    data["name"] = data["zone_name"]
    data["aqi"] = data["aqi"].round().astype(int)
    data["category"] = data["aqi"].map(get_category)
    data["color"] = data["category"].map(lambda c: hex_rgb(AQI_COLORS[c]))
    data["label"] = data["aqi"].astype(str)
    data["hour_ist"] = data["hour"].dt.tz_convert("Asia/Kolkata")
    return data.sort_values("hour")


st.title("Time-lapse map")
st.caption("Drag the slider, or press Play, to watch hourly AQI change across Bengaluru's neighbourhoods. "
           "Values are historical IDW estimates, not live readings.")

days = st.select_slider("History window (days)", options=[1, 2, 3, 7, 14, 30, 90], value=7)

try:
    with loading("neighbourhood"):
        data = load_frames(days)
except (OSError, ValueError, KeyError) as error:
    st.error(f"Could not build the time-lapse: {error}. "
             "Run: python -m modules.historical_neighborhood_aqi")
    st.stop()

if data.empty:
    st.warning("No valid hourly AQI in data/historical_neighborhood_aqi.csv for this window.")
    st.stop()

hours = sorted(data["hour"].unique())
stamp = {h: pd.Timestamp(h).tz_convert("Asia/Kolkata").strftime("%d %b %Y, %H:%M IST") for h in hours}

# Advance one step before the slider is created (Play mode)
if st.session_state.pop("_tl_advance", False):
    now = hours.index(st.session_state["tl_hour"]) if st.session_state.get("tl_hour") in hours else 0
    st.session_state["tl_hour"] = hours[(now + 1) % len(hours)]
if st.session_state.get("tl_hour") not in hours:
    st.session_state["tl_hour"] = hours[0]

left, right = st.columns([1, 3])
playing = left.toggle("Play", key="tl_play")
delay = left.select_slider("Speed", options=["Slow", "Medium", "Fast"], value="Medium")
chosen = right.select_slider("Hour", options=hours, key="tl_hour", format_func=lambda h: stamp[h])

frame = data[data["hour"] == chosen]
view = pdk.ViewState(latitude=float(data["lat"].mean()), longitude=float(data["lon"].mean()), zoom=10.3)
dots = pdk.Layer("ScatterplotLayer", data=frame, get_position="[lon, lat]", get_fill_color="color",
                 get_radius=420, opacity=0.85, stroked=True, get_line_color=[255, 255, 255],
                 line_width_min_pixels=2, pickable=True)
text = pdk.Layer("TextLayer", data=frame, get_position="[lon, lat]", get_text="label", get_size=11,
                 get_color=[255, 255, 255], get_alignment_baseline="'center'")
st.pydeck_chart(pdk.Deck(layers=[dots, text], initial_view_state=view,
                         tooltip={"text": "{name}\nAQI {aqi} · {category}"}), height=520)

legend = "".join(
    f'<span style="display:inline-block;margin:0 14px 6px 0"><i style="display:inline-block;width:12px;'
    f'height:12px;border-radius:50%;background:{color};margin-right:6px"></i>{name}</span>'
    for name, color in AQI_COLORS.items())
st.markdown(legend, unsafe_allow_html=True)

a, b, c = st.columns(3)
worst = frame.loc[frame["aqi"].idxmax()]
a.metric("City average AQI", int(round(frame["aqi"].mean())))
b.metric("Worst neighbourhood", str(worst["name"]), f"AQI {int(worst['aqi'])}", delta_color="off")
c.metric("Neighbourhoods reporting", len(frame))

st.line_chart(data.groupby("hour_ist")["aqi"].mean().rename("Average AQI"))

if playing:
    time.sleep({"Slow": 1.5, "Medium": 0.7, "Fast": 0.25}[delay])
    st.session_state["_tl_advance"] = True
    st.rerun()
