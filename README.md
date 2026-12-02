# KXMR Model Meteograms

Live time-height meteograms for KXMR (Cape Canaveral SFS) from seven models, drawn in the browser each time the page opens:

**https://astromet.github.io/ksc-meteograms/**

| Model | Source | Length |
|---|---|---|
| GFS 0.25° | Open-Meteo | 7 days |
| ECMWF IFS 0.25° | Open-Meteo | 7 days |
| UKMET (Met Office Global 10 km) | Open-Meteo | ~6.5 days |
| ICON (DWD Global) | Open-Meteo | 7 days |
| GEM (ECCC Global) | Open-Meteo | 7 days |
| HRRR 3 km | Open-Meteo | 48 hours |
| RRFS 3 km (00/06/12/18Z runs) | Open-Meteo | 84 hours |

Shading: RH ≥70/80/90%. Isotherms +5 to −20 °C (0 °C blue). Wind barbs colored by speed. Red NOW line at the current time.

`index.html` loads `meteogram.js`, which fetches the newest run and draws the chart in the browser.

**Earlier runs.** The **Run** menu (top right) shows the 4 runs before the latest. `.github/workflows/archive-runs.yml` runs `scripts/archive_runs.py` every 30 minutes: when a model has a new run it saves that run's data (the hours the chart draws) to the `runs` branch, keeping the latest 5 per model (26 hourly runs for HRRR, so the menu can offer the HRRR runs 6, 12, 18 and 24 hours back), and the page draws saved runs from there with the same code. The `runs` branch is rewritten as one commit each time, so it does not build up history. Models and levels in `archive_runs.py` must match `MODELS` in `meteogram.js`.
