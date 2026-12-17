# AirPulse — Hyperlocal Air Quality Monitoring & Early Warning

> CODE4CLIMATE hackathon project

## Team details
- **Team number:** [ENTER TEAM NUMBER]
- **Team name:** [ENTER TEAM NAME]
- **Team members:** [ENTER ALL MEMBER NAMES]

## Project overview
AirPulse is a hyperlocal air-quality monitoring and analytics prototype. It combines air-pollution observations from monitoring stations with spatial interpolation to estimate pollutant concentrations across selected neighbourhoods. It calculates project-style Air Quality Index (AQI), explores historical trends, identifies potential pollution hotspots, and displays a 48-hour persistence-baseline forecast.

The prototype focuses on three demonstration zones: North Market (Z01), East Park (Z02), and South Gate (Z03).

**Scientific caveats:** Neighbourhood concentrations produced by interpolation are estimates, not direct readings from sensors located in those neighbourhoods. The current 48-hour forecast is a persistence baseline, not an independently trained machine-learning forecast. AQI outputs are the team's CPCB-style implementation, not official CPCB bulletins or certified regulatory measurements.

## Key functionalities
- Collects current and historical station observations from OpenAQ.
- Cleans historical observations and separates flagged/rejected records for review.
- Calculates pollutant sub-indices and overall AQI using the project's breakpoint, rolling-average and data-coverage rules.
- Uses Inverse Distance Weighting (IDW) to estimate pollutant concentrations at target neighbourhoods.
- Validates interpolation using leave-one-station-out testing at monitoring stations.
- Displays historical station and neighbourhood AQI trends.
- Detects potential hotspots at AQI >= 200 or an AQI rise >= 50 over six hours.
- Displays a 48-hour PM2.5/PM10 persistence baseline and AQI baseline where input data is sufficient.
- Provides an interactive Streamlit dashboard with maps, charts, AQI cards, hotspot status and forecasts.

## Technology stack
- Python, Streamlit
- Pandas, NumPy
- SQLite
- PyDeck / Streamlit map
- OpenAQ API
- Inverse Distance Weighting (IDW)

## Workflow
1. Collect current and historical pollutant observations from OpenAQ.
2. Clean historical records; keep flagged and rejected records separate.
3. Calculate station-level pollutant sub-indices and historical AQI.
4. Store station, neighbourhood, observation and AQI records in SQLite.
5. Estimate pollutant concentrations for target neighbourhoods using IDW.
6. Validate spatial interpolation against held-out station observations.
7. Calculate historical neighbourhood AQI using rolling-window and data-coverage checks.
8. Detect historical hotspots using the configured AQI and six-hour rise thresholds.
9. Generate the 48-hour persistence-baseline pollutant forecast and AQI baseline.
10. Display results in the Streamlit dashboard.

### IDW method
\[
\hat C(x)=\frac{\sum_i C_i/d_i^p}{\sum_i 1/d_i^p}
\]
where \(C_i\) is a station concentration, \(d_i\) is its distance to the target neighbourhood, and \(p\) is the IDW power. The configured power is 1.0 and the maximum donor distance is 25 km.

### AQI data-coverage rules
- PM2.5, PM10, NO2 and SO2: trailing 24-hour mean, with at least 16 valid hourly values.
- CO and O3: trailing 8-hour mean; the project additionally requires 8 values in that window and at least 16 values in the trailing 24-hour window.
- Overall AQI: at least three valid pollutant sub-indices, including PM2.5 or PM10.
- CO is converted to mg/m³ when required by the project's breakpoint table.

## Setup
Prerequisites: Python 3.10+, Git, and an internet connection for API-based collection/package installation.

```bash
git clone https://github.com/Cheru-Karthik/AirPulse.git
cd AirPulse
python -m venv venv
```

Windows PowerShell activation and dependency installation:
```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create `requirements.txt` from the working environment with `pip freeze > requirements.txt` if it is not already included.

## Run the application
From the project root:
```powershell
python -m streamlit run APP.py
```
Open the local URL printed by Streamlit (normally http://localhost:8501).

## Usage
1. Start the Streamlit application.
2. Open **Neighbourhood Monitor** to view historical AQI estimates, map locations, hotspot status and trends.
3. Open **Forecast** to view the 48-hour PM2.5/PM10 persistence baseline and AQI baseline when available.
4. Open **Alerts** to inspect alert outputs.
5. Open **Historical Insights** to explore station-level historical AQI and pollutant information.
6. Check timestamps and freshness labels before interpreting results.

## Data files and large-file note
The local development database, its backup, and several generated historical CSVs are hundreds of megabytes. They are intentionally excluded from ordinary Git storage. Place required data files in the `data/` directory before running modules that depend on them. Commit only small, non-sensitive demo data after checking its size and confirming that sharing is permitted.

Never commit API keys, `.env` files, passwords, or private credentials. If judges need the full database or original historical datasets, share them separately through an approved file-sharing service with viewer access and add the link here:

**Dataset / database download:** [ADD ACCESSIBLE LINK OR WRITE “AVAILABLE ON REQUEST”]

## Validation
Run the project's read-only check (once the corresponding module and data outputs are present):
```powershell
python -m modules.final_project_check
```

## Data sources and acknowledgements
- OpenAQ — https://openaq.org/
- Python — https://www.python.org/
- Streamlit — https://streamlit.io/
- Pandas — https://pandas.pydata.org/
- NumPy — https://numpy.org/
- SQLite — https://www.sqlite.org/

AQI values are project calculations based on the team's CPCB-style implementation. They should not be represented as official CPCB publications.

## Team contributions
- **Team member 1:** Data collection, cleaning, AQI calculations and database.
- **Team member 2:** Hyperlocal IDW estimation, spatial validation, historical neighbourhood AQI and hotspot detection.
- **Team member 3:** Forecast generation, forecast outputs and alert integration.

---
Built during the CODE4CLIMATE development challenge.
