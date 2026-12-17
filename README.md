# 🌬️ AirPulse

**Hyperlocal air quality monitoring, forecasting and early warning for Bengaluru.**

AirPulse converts station readings into neighbourhood-level air quality estimates, calculates the Indian CPCB Air Quality Index (AQI), projects it 48 hours ahead, raises early warnings, and presents everything in an interactive Streamlit dashboard.

---
**Team number: 7,
Team name:ApeX,
Names of all team members:Cheru Kerthik S**
## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Key Functionalities](#2-key-functionalities)
3. [Step-by-Step Project Workflow](#3-step-by-step-project-workflow)
4. [Setup and Installation](#4-setup-and-installation)
5. [Usage Instructions](#5-usage-instructions)
6. [Project Structure](#6-project-structure)
7. [Data Files and Columns](#7-data-files-and-columns)
8. [Customisation](#8-customisation)
9. [Limitations and Future Work](#9-limitations-and-future-work)
10. [Team and License](#10-team-and-license)

---

## 1. Project Overview

### Problem
City-wide AQI figures hide how much air quality differs from one neighbourhood to the next. Bengaluru's pollution varies sharply between traffic corridors, industrial belts and green areas, but residents usually only see a single city or station number, with no advance warning of bad air.

### Solution
AirPulse provides **hyperlocal** air quality for 50+ Bengaluru neighbourhoods (Indiranagar, Koramangala, Whitefield, Electronic City, Hebbal, Jayanagar and more). It:

- estimates pollutant levels for every neighbourhood from nearby monitoring stations using Inverse Distance Weighting (IDW),
- calculates AQI using official **CPCB breakpoints**,
- produces a **48-hour forecast** for each neighbourhood,
- generates **early-warning alerts** when air turns Poor or worsens quickly,
- visualises current, forecast and historical conditions on an interactive dashboard.

### Technology stack

| Layer | Tools |
|---|---|
| Language | Python 3.9+ |
| Data processing | pandas |
| Dashboard | Streamlit |
| Maps and charts | PyDeck, Altair, Plotly, HTML5 Canvas |
| Front-end styling | Custom CSS (dark glass theme), JavaScript |
| Data storage | CSV files |

---

## 2. Key Functionalities

| # | Functionality | Description |
|---|---|---|
| 1 | **Neighbourhood-level AQI** | AQI for 50+ zones using PM2.5, PM10, NO2, SO2, CO and O3 with CPCB breakpoints; reports the prominent pollutant. |
| 2 | **IDW spatial estimation** | Pollutant concentrations are interpolated from monitoring stations to each neighbourhood. |
| 3 | **48-hour forecast** | Hourly forecast for every zone (currently a persistence baseline, see [Limitations](#9-limitations-and-future-work)). |
| 4 | **Early-warning alerts** | Flags AQI of 201+ (Poor or worse), category worsening hour to hour, and a rise of 50+ points within 6 hours. Thresholds are configurable. Alerts run per neighbourhood. |
| 5 | **Data freshness tracking** | Every forecast is labelled Fresh (up to 3 h), Delayed (3 to 6 h), Stale (over 6 h) or Unknown, based on the oldest contributing station. Data older than 6 hours is rejected. |
| 6 | **Interactive home page** | City-average AQI, highest and lowest zones, glowing heatmap, searchable neighbourhood cards, detail side panel, command palette (`Ctrl + K`), animated wind background. |
| 7 | **Time-lapse map** | Play or scrub hourly historical AQI (1 to 30 days) across the city, with a hotspot ranking and a city-vs-neighbourhood trend chart. |
| 8 | **Neighbourhood monitor** | Latest valid AQI snapshot with top-polluted zones as cards and every zone in a table. |
| 9 | **Six AQI categories** | Good, Satisfactory, Moderate, Poor, Very Poor, Severe, colour-coded throughout. |
| 10 | **Polished UX** | Floating tab dock, loading skeletons, accessible focus states, reduced-motion support, responsive layout. |

### AQI categories (CPCB)

| AQI | Category |
|---|---|
| 0 – 50 | Good |
| 51 – 100 | Satisfactory |
| 101 – 200 | Moderate |
| 201 – 300 | Poor |
| 301 – 400 | Very Poor |
| 401 – 500 | Severe |

---

## 3. Step-by-Step Project Workflow

```
 Station readings
       │  (1) collect
       ▼
 data/neighborhood_history.csv  +  data/neighborhoods.csv
       │  (2) IDW interpolation
       ▼
 data/neighborhood_estimates.csv
       │  (3) filter, freshness check, CPCB AQI     [prediction.py]
       ▼
 data/neighborhood_forecasts.csv   (PM2.5 / PM10, 48 h)
 data/forecast_aqi.csv             (AQI, category, pollutant, freshness, 48 h)
       │  (4) alert rules                           [alert_system.py]
       ▼
 Alerts per neighbourhood
       │  (5) visualise                             [APP.py + pages/ + ui.py]
       ▼
 Streamlit dashboard
```

**Step 1: Define neighbourhoods.** `data/neighborhoods.csv` holds each zone's id, name and coordinates. `add_locations.py` adds new zones, skipping duplicates, zones within 0.6 km of an existing one, and coordinates outside Bengaluru.

**Step 2: Collect observations.** Hourly station readings of pollutants (PM2.5, PM10, NO2, SO2, O3, NH3 and others) are stored in `data/neighborhood_history.csv`. Timestamps may be ISO strings or Excel serial dates; Excel serials are treated as Asia/Kolkata and converted to UTC.

**Step 3: Estimate pollution per neighbourhood.** IDW interpolation converts station values into per-zone estimates saved in `data/neighborhood_estimates.csv`, along with the timestamp of the latest and oldest contributing station.

**Step 4: Clean and filter.** `prediction.py` keeps only rows with status `estimated`, valid non-negative values and valid timestamps. It computes the age of each estimate from the oldest contributing station and drops anything older than 6 hours.

**Step 5: Calculate AQI.** Pollutant names and units are normalised (CO converted from µg/m³ to mg/m³) and passed to `calculate_cpcb_aqi()` in `modules/aqi_calculation.py`. At least 3 pollutants, including PM2.5 or PM10, are required. The function returns the AQI, category, prominent pollutant and status.

**Step 6: Forecast 48 hours.** For each zone, the latest valid PM2.5 and PM10 are carried forward for 48 hourly steps (persistence baseline), and the AQI is projected for each hour. Results are saved to `neighborhood_forecasts.csv` and `forecast_aqi.csv`.

**Step 7: Generate alerts.** `alert_system.py` assigns categories and runs `generate_alerts_by_location()` separately for each neighbourhood, checking high AQI, category deterioration and rapid rise.

**Step 8: Visualise.** The Streamlit app reads the CSV outputs. `APP.py` is the home page; `pages/` holds the Time-lapse, Neighbourhood Monitor, Forecast and Alerts pages; `ui.py` supplies the shared theme and navigation.

**Step 9 (one-time maintenance scripts).**
- `scale_up.py` patches the project for 50+ zones (search box, per-zone alerts, 80% zone coverage rule instead of a fixed 3, smaller map markers).
- `add_tabs.py` inserts the floating tab bar into every file in `pages/`.
- Every script that edits files first saves a backup (`data_backup/`, `scale_up_backup/`, `pages_backup/`).

---

## 4. Setup and Installation

### Prerequisites
- Python 3.9 or newer
- pip
- Git

### Installation

```bash
# 1. Clone the repository
git clone <your-repository-url>
cd Airpulse

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install streamlit pandas pydeck altair plotly
```

If the repository contains a `requirements.txt`, use `pip install -r requirements.txt` instead.

### One-time project preparation
Run these in order from the project folder. Each makes a backup first and skips work that is already done.

```bash
python add_locations.py   # add neighbourhoods to data/neighborhoods.csv
python scale_up.py        # prepare the project for 50+ zones
python add_tabs.py        # add the tab bar to every page
```

Make sure `data/neighborhood_history.csv` and `data/neighborhood_estimates.csv` contain data for the neighbourhoods in `neighborhoods.csv` (see [Data Files](#7-data-files-and-columns)).

### Verify the installation

```bash
python test_aqi.py
```
This prints the AQI result for a sample of PM2.5, PM10 and NO2 values.

---

## 5. Usage Instructions

### Step 1: Generate the forecast
```bash
python prediction.py
```
This creates `data/neighborhood_forecasts.csv` and `data/forecast_aqi.csv` and prints a per-neighbourhood AQI summary. Re-run it whenever `neighborhood_estimates.csv` is refreshed.

### Step 2: Launch the dashboard
```bash
streamlit run APP.py
```
Open the URL shown in the terminal (usually http://localhost:8501).

### Step 3: Explore

| Page | How to use it |
|---|---|
| **AirPulse (home)** | Read the city-average AQI and highest/lowest zones. Hover the heatmap for details. Type in **Search neighbourhoods** to filter cards; click a card to open its detail panel. Press `Ctrl + K` for the command palette; use the topic chips to learn about AQI categories and pollutants. |
| **Forecast / Alerts** | View each neighbourhood's 48-hour outlook and any early warnings (Poor or worse air, category change, rapid rise). |
| **Neighbourhood Monitor** | See the latest valid AQI for the top 8 polluted zones, with all zones listed in a table. |
| **Timelapse** | Choose a history window (1 to 30 days), press **Play** or drag the **Hour** slider, adjust **Speed**, and pick a neighbourhood to compare against the city average. Dots show each zone's AQI; the red dashed line marks the hour shown on the map. |

Use the floating tab bar at the top to switch between pages.

### Using the alert function in code

```python
import pandas as pd
from alert_system import generate_alerts_by_location

forecast = pd.read_csv("data/forecast_aqi.csv")
alerts = generate_alerts_by_location(forecast, rapid_rise_threshold=50, window_hours=6)
print(alerts)
```

### Troubleshooting

| Problem | Fix |
|---|---|
| "No readings yet. Run prediction.py" | Run `python prediction.py` first. |
| "No usable PM2.5/PM10 IDW estimates found" | Estimates are older than 6 hours; refresh `neighborhood_estimates.csv`. |
| `ModuleNotFoundError: modules` | Run commands from the project root; `modules/__init__.py` must exist (`scale_up.py` creates it). |
| Time-lapse shows no data | Check that `location_id` values in `neighborhood_history.csv` match `neighborhoods.csv`. |

---

## 6. Project Structure

```
Airpulse/
├── APP.py                      # Home page (Streamlit entry point)
├── prediction.py               # 48 h forecast and AQI generation
├── alert_system.py             # AQI categories and alert rules
├── ui.py                       # Theme, tab dock, wind banner, loaders
├── test_aqi.py                 # Quick check of the AQI function
├── add_locations.py            # Add neighbourhoods (one-time)
├── scale_up.py                 # Patch project for 50+ zones (one-time)
├── add_tabs.py                 # Add tab bar to pages (one-time)
├── add_timelapse.py            # Source of the Time-lapse page
│
├── modules/
│   ├── __init__.py
│   ├── aqi_calculation.py      # calculate_cpcb_aqi()
│   ├── historical_hotspot_report.py
│   └── final_project_check.py
│
├── pages/
│   ├── Timelapse.py
│   ├── NEIGHBORHOOD_MONITOR.py
│   └── ...                     # Forecast, Alerts and other pages
│
└── data/
    ├── neighborhoods.csv
    ├── neighborhood_history.csv
    ├── neighborhood_estimates.csv
    ├── neighborhood_forecasts.csv   # generated
    └── forecast_aqi.csv             # generated
```

---

## 7. Data Files and Columns

| File | Required columns |
|---|---|
| `neighborhoods.csv` | id (`location_id`, `zone_id` or `id`), `name`, latitude, longitude |
| `neighborhood_history.csv` | `timestamp`, `location_id`, plus any of `pm25`, `pm10`, `no2`, `so2`, `o3`, `nh3` |
| `neighborhood_estimates.csv` | `zone_id`, `zone_name`, `pollutant`, `estimate`, `unit`, `status`, `latest_source_timestamp` (optional: `oldest_source_timestamp`, `oldest_source_age_minutes`) |
| `forecast_aqi.csv` (generated) | `forecast_time`, `location_id`, `predicted_aqi`, `category`, `prominent_pollutant`, `status`, `input_pollutant_count`, `input_data_age_minutes`, `data_status` |

---

## 8. Customisation

- **Zones:** edit the `NEW` list in `add_locations.py` (coordinates must be within lat 12.7–13.3, lon 77.3–77.9).
- **Alert sensitivity:** `generate_alerts(forecast, rapid_rise_threshold=50, window_hours=6)`.
- **Freshness limits:** `FRESH_INPUT_AGE_MINUTES` (180) and `MAX_FORECAST_INPUT_AGE_MINUTES` (360) in `prediction.py`.
- **Look and feel:** `AQI_COLORS` and `CSS` in `ui.py`.
- **New page:** add a file to `pages/` and call `apply_theme(__file__)` after `st.set_page_config`; the tab dock updates automatically.

---

## 9. Limitations and Future Work

**Current limitations**
- The 48-hour forecast is a **persistence baseline**: the latest valid PM2.5/PM10 estimates are carried forward, so forecast AQI is flat per neighbourhood. It is not a trained prediction model.
- Accuracy in a zone depends on the density and freshness of nearby stations.
- CO is excluded from the Time-lapse AQI because its unit varies between sources.
- Informational only; not a substitute for official CPCB or health advisories.

**Future work**
- Train a time-series model (e.g. gradient boosting or LSTM) on `neighborhood_history.csv`, adding weather features, and validate against observations.
- Track forecast accuracy (predicted vs observed).
- Health advice per category and push/email notifications for alerts.
- Live data ingestion instead of CSV files.

---

## 10. Team and License

**Team:** _add team name, member names and roles here._

**License:** _add a license (e.g. MIT) before submission._
