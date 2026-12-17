"""Run once from the Airpulse folder, AFTER add_locations.py: python scale_up.py
Prepares AirPulse for ~50+ neighbourhoods. Every file it changes is copied to scale_up_backup/ first."""
import ast
import shutil
from pathlib import Path

root = Path(__file__).resolve().parent
backup = root / "scale_up_backup"

# 1. Folders (only created if missing; nothing is moved or deleted)
for folder in ["data", "data_backup", "pages", "pages_backup", "modules"]:
    (root / folder).mkdir(exist_ok=True)
init = root / "modules" / "__init__.py"
if not init.exists():
    init.write_text("", encoding="utf-8")


def patch(path, edits, check_python=False, done_marker=None):
    """edits: list of (old, new). Skips the file if it is missing or already patched."""
    if not path.exists():
        print("Skipped (not found):", path.relative_to(root))
        return
    raw = path.read_bytes().decode("utf-8-sig")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")
    if done_marker and done_marker in text:
        print("Already done:", path.relative_to(root))
        return
    for old, new in edits:
        if old not in text:
            print(f"NOT CHANGED {path.name}: could not find this text:\n  {old[:70]!r}")
            return
        text = text.replace(old, new, 1)
    if check_python:
        ast.parse(text)
    backup.mkdir(exist_ok=True)
    shutil.copy2(path, backup / path.name)
    path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    print("Patched:", path.relative_to(root))


# 2. alert_system.py: run alerts per neighbourhood so zones are never compared with each other
ALERTS_ADD = '''

def generate_alerts_by_location(forecast, **kwargs):
    """generate_alerts, run separately for every location_id (adds a location_id column)."""
    if "location_id" not in forecast.columns:
        return generate_alerts(forecast, **kwargs)
    parts = []
    for location_id, group in forecast.groupby("location_id"):
        alerts = generate_alerts(group, **kwargs)
        if not alerts.empty:
            alerts.insert(0, "location_id", location_id)
            parts.append(alerts)
    if not parts:
        return pd.DataFrame()
    return pd.concat(parts, ignore_index=True).sort_values("forecast_time").reset_index(drop=True)
'''
alerts = root / "alert_system.py"
if alerts.exists():
    text = alerts.read_bytes().decode("utf-8-sig")
    if "generate_alerts_by_location" not in text:
        crlf = "\r\n" in text
        new = text.rstrip() + "\n" + ALERTS_ADD
        ast.parse(new.replace("\r\n", "\n"))
        backup.mkdir(exist_ok=True)
        shutil.copy2(alerts, backup / alerts.name)
        alerts.write_bytes((new.replace("\n", "\r\n") if crlf else new).encode("utf-8"))
        print("Patched:", alerts.name)
    else:
        print("Already done:", alerts.name)

# 3. APP.py: search box so 50+ neighbourhood cards stay easy to use
patch(root / "APP.py", [
    ('<h2>Neighbourhood forecast AQI</h2><div class="grid" id="cards">',
     '<h2>Neighbourhood forecast AQI</h2>'
     '<input id="zf" placeholder="Search neighbourhoods" aria-label="Search neighbourhoods" '
     'style="width:100%;margin-bottom:14px;font:inherit;padding:10px;border-radius:12px;border:1px solid #CFD7D6">'
     '<div class="grid" id="cards">'),
    ("""setTimeout(()=>{const box=$('cards');box.innerHTML='';
if(!Z.length){box.innerHTML='<div class="glass">No readings yet. Run prediction.py to create data/forecast_aqi.csv.</div>';return}
Z.forEach(z=>{""",
     """function cards(f=''){const box=$('cards');box.innerHTML='';
if(!Z.length){box.innerHTML='<div class="glass">No readings yet. Run prediction.py to create data/forecast_aqi.csv.</div>';return}
const shown=Z.filter(z=>z.name.toLowerCase().includes(f.trim().toLowerCase()));
if(!shown.length){box.innerHTML='<div class="glass">No neighbourhood matches your search.</div>';return}
shown.forEach(z=>{"""),
    ("""b.onclick=()=>openZone(z);box.appendChild(b);b.querySelectorAll('[data-n]').forEach(count)});
toast('Forecast data loaded')},700);""",
     """b.onclick=()=>openZone(z);box.appendChild(b);b.querySelectorAll('[data-n]').forEach(count)})}
setTimeout(()=>{cards();toast('Forecast data loaded')},700);
$('zf').oninput=e=>cards(e.target.value);"""),
], check_python=True, done_marker='id="zf"')

# 4. pages/Timelapse.py: smaller dots so 50+ neighbourhoods do not overlap
patch(root / "pages" / "Timelapse.py", [
    ("get_radius=1100", "get_radius=420"),
    ("get_size=16", "get_size=11"),
], check_python=True, done_marker="get_radius=420")

# 5. modules/historical_hotspot_report.py: it demanded valid AQI for exactly "all three" zones
patch(root / "modules" / "historical_hotspot_report.py", [
    ("    zone_count = valid.groupby(\"timestamp_utc\")[\"zone_id\"].nunique()\n    common_times = zone_count[zone_count >= 3].index\n",
     "    zone_count = valid.groupby(\"timestamp_utc\")[\"zone_id\"].nunique()\n"
     "    needed = max(3, int(0.8 * valid[\"zone_id\"].nunique()))  # 80% of zones, not a fixed 3\n"
     "    common_times = zone_count[zone_count >= needed].index\n"),
    ('"No timestamp has valid AQI for all three neighbourhoods. "',
     'f"No timestamp has valid AQI for at least {needed} neighbourhoods. "'),
], check_python=True, done_marker="needed = max(3")

# 6. modules/final_project_check.py: message said "all 3"; "common snapshot" needed every zone at once
patch(root / "modules" / "final_project_check.py", [
    ('f"all 3 expected zones present: {\', \'.join(sorted(zones))}"',
     'f"all {len(zones)} expected zones present"'),
    ("common = per_time[per_time >= len(EXPECTED_ZONES)].index",
     "common = per_time[per_time >= max(3, int(0.8 * len(EXPECTED_ZONES)))].index"),
], check_python=True, done_marker="all {len(zones)} expected")

# 7. pages/NEIGHBORHOOD_MONITOR.py: cards were one column per zone (unreadable with 58 zones)
patch(root / "pages" / "NEIGHBORHOOD_MONITOR.py", [
    ("    common_times = common_counts[common_counts >= 3].index\n",
     "    needed = max(3, int(0.8 * valid[\"zone_id\"].nunique()))  # 80% of zones, not a fixed 3\n"
     "    common_times = common_counts[common_counts >= needed].index\n"),
    ('"No timestamp contains valid AQI for all three neighbourhoods. "',
     'f"No timestamp contains valid AQI for at least {needed} neighbourhoods. "'),
    ('f"All three zones shown at {local_time:%d %b %Y, %I:%M %p} IST "',
     'f"{len(latest)} of {valid[\'zone_id\'].nunique()} zones have valid AQI at {local_time:%d %b %Y, %I:%M %p} IST "'),
    ("    columns = st.columns(len(latest))\n    for column, row in zip(columns, latest.itertuples(index=False)):\n",
     "    cards = latest.sort_values(\"aqi\", ascending=False).head(8)\n"
     "    st.caption(f\"Showing the {len(cards)} highest-AQI neighbourhoods; all {len(latest)} are in the table below.\")\n"
     "    slots = []\n"
     "    for _ in range(0, len(cards), 4):\n"
     "        slots.extend(st.columns(4))\n"
     "    for column, row in zip(slots, cards.itertuples(index=False)):\n"),
    ("get_radius=190,", "get_radius=450,"),
    ("get_size=15,", "get_size=11,"),
    ("zoom=11.8,\n        min_zoom=11.5,", "zoom=10.4,\n        min_zoom=9,"),
    ("zoom=11.8,\n            use_container_width=True,", "zoom=10.4,\n            use_container_width=True,"),
    ('"Map centred on the three target neighbourhoods. Marker colour represents "',
     '"Map of all neighbourhoods. Marker colour represents "'),
], check_python=True, done_marker="needed = max(3")

print("\nNow refresh the data (see the order in the chat), then: streamlit run APP.py")
