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

Shading: RH ≥70/80/90%. Isotherms +5 to −20 °C (0 °C blue). Wind barbs colored by speed. Red NOW line at the current time. Along the bottom, the model's 10-m wind speed (green line) and gusts (blue +), in knots.

`index.html` loads `meteogram.js`, which fetches the newest run and draws the chart in the browser.

**Earlier runs.** The **Run** menu (top right) shows each model's 00/06/12/18Z runs from the 24 hours before its latest run, so every model offers the same times (GEM runs only at 00/12Z). `.github/workflows/archive-runs.yml` stays running and runs `scripts/archive_runs.py` every 10 minutes (GitHub's own schedule is unreliable; the cron only restarts it): when a model has a new run it saves that run's data (the hours the chart draws) to the `runs` branch, keeping the latest 5 per model (for HRRR, only its 00/06/12/18Z runs; the HRRR tab shows the newest of those, not the newest hourly run), and the page draws saved runs from there with the same code. The `runs` branch is rewritten as one commit each time, so it does not build up history. Models and levels in `archive_runs.py` must match `MODELS` in `meteogram.js`.
