# AirPulse — Demo Guide

## Demo order (3–4 minutes)
1. Open the main AirPulse app and introduce the monitoring, spatial estimation, AQI, hotspot and forecast workflow.
2. Open Neighbourhood Monitor. Show North Market (Z01), East Park (Z02) and South Gate (Z03), the map and AQI cards.
3. Explain that neighbourhood concentrations are IDW estimates based on monitoring stations, not direct sensor readings inside each neighbourhood.
4. Show the historical trends and hotspot status. The configured hotspot rules are AQI >= 200 or a six-hour AQI rise >= 50.
5. Show the 48-hour PM2.5/PM10 and AQI baseline. Be clear: this is a persistence baseline, not a trained future-pollution ML model.
6. Point out timestamp and freshness labels. Do not describe delayed readings as live.

## Technical points
- IDW: C_hat(x) = sum(C_i / d_i^p) / sum(1 / d_i^p); configured p = 1.0 and donor radius = 25 km.
- PM2.5, PM10, NO2, SO2 use a trailing 24-hour average with at least 16 hourly values.
- CO and O3 use a trailing 8-hour average; the project also checks coverage across the trailing 24 hours.
- Overall AQI requires at least three valid pollutant sub-indices, including PM2.5 or PM10.
- Spatial validation is leave-one-station-out testing at existing monitoring-station locations, not validation against independent sensors inside each target neighbourhood.
- AQI is the team's CPCB-style implementation, not an official CPCB bulletin or certified regulatory measurement.

## Before presenting
- Run `python -m modules.final_project_check` when the required data and module files are available.
- Run the dashboard with `python -m streamlit run APP.py`.
- Check that all three map markers are visible.
- Confirm forecast values and AQI rows are present.
- Check the freshness warning and explain delayed data honestly.
