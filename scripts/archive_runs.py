#!/usr/bin/env python3
"""Save the newest run of each model so the dashboard can show earlier runs.

Run by .github/workflows/archive-runs.yml every 30 minutes. For each model it reads
Open-Meteo's run metadata; when a run is not saved yet it fetches the same data the
dashboard fetches (meteogram.js) and writes it, trimmed to the hours the chart draws,
to <out>/<model>/<YYYYMMDDHH>.json. It keeps the newest KEEP runs per model and
rewrites <out>/index.json (for HRRR only its 00/06/12/18Z runs are saved), which the dashboard reads to fill its run menu.

Usage: archive_runs.py OUT_DIR
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

KEEP = 5  # the latest run + the 4 before it
# the run menu offers only 00/06/12/18Z runs, so for HRRR (hourly) save just those
SYNOPTIC_ONLY = {"hrrr"}
LAT, LON = 28.4676, -80.5668
FULL = [1000, 975, 950, 925, 900, 850, 800, 750, 700, 650, 600, 550, 500, 450, 400, 350, 300, 250, 200, 150]
# must match MODELS in meteogram.js (api, model, metadata name, levels, hours kept, hour step)
MODELS = {
    "gfs":   ("gfs",      "gfs_global",                     "ncep_gfs025",                    FULL, 168, 3),
    "ecmwf": ("ecmwf",    "ecmwf_ifs025",                   "ecmwf_ifs025",                   [1000, 925, 850, 700, 600, 500, 400, 300, 250, 200, 150], 168, 3),
    "ukmo":  ("forecast", "ukmo_global_deterministic_10km", "ukmo_global_deterministic_10km", FULL, 168, 3),
    "icon":  ("dwd-icon", "icon_global",                    "dwd_icon",                       FULL, 168, 3),
    "gem":   ("gem",      "gem_global",                     "cmc_gem_gdps_15km",              FULL, 168, 3),
    "hrrr":  ("gfs",      "ncep_hrrr_conus",                "ncep_hrrr_conus",                FULL, 48, 1),
    "rrfs":  ("gfs",      "ncep_rrfs_conus",                "ncep_rrfs_conus",                FULL, 84, 3),
}
VARS = ["temperature", "relative_humidity", "wind_speed", "wind_direction", "geopotential_height"]
UA = "ksc-meteograms run archive (github.com/Astromet/ksc-meteograms)"


def get_json(url, tries=3):
    err = None
    for k in range(tries):
        if k:
            time.sleep(15 * k)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                j = json.load(r)
            if isinstance(j, dict) and j.get("error"):
                raise RuntimeError(j.get("reason"))
            return j
        except Exception as e:  # noqa: BLE001 - retry any network/API failure
            err = e
    raise RuntimeError(f"{url[:90]}...: {err}")


def save_run(out, key):
    api, mdl, meta, levels, hours, step = MODELS[key]
    m = get_json(f"https://api.open-meteo.com/data/{meta}/static/meta.json")
    run = datetime.fromtimestamp(m["last_run_initialisation_time"], timezone.utc)
    if datetime.now(timezone.utc) - run > timedelta(hours=60):
        return f"{key}: run metadata is stale ({run:%Y-%m-%d %HZ}), skipped"
    if key in SYNOPTIC_ONLY and run.hour % 6:
        return f"{key}: {run:%d/%HZ} is not a 00/06/12/18Z run, not saved"
    name = f"{run:%Y%m%d%H}.json"
    path = os.path.join(out, key, name)
    if os.path.exists(path):
        return f"{key}: {run:%d/%HZ} already saved"
    hourly = ",".join(f"{v}_{l}hPa" for v in VARS for l in levels) + ",wind_speed_10m,wind_gusts_10m"
    d = get_json(f"https://api.open-meteo.com/v1/{api}?latitude={LAT}&longitude={LON}&hourly={hourly}"
                 f"&models={mdl}&forecast_days=8&wind_speed_unit=kn&timezone=GMT")
    h = d["hourly"]
    keep = []
    for i, t in enumerate(h["time"]):
        dt = (datetime.fromisoformat(t + ":00+00:00") - run).total_seconds() / 3600
        if 0 <= dt <= hours and dt % step == 0:
            keep.append(i)
    t850 = h.get("temperature_850hPa") or []
    if sum(1 for i in keep if t850[i] is not None) < 3:
        return f"{key}: {run:%d/%HZ} has no data yet, will retry"
    rnd = lambda v: None if v is None else round(v, 1)  # noqa: E731
    slim = {"time": [h["time"][i] for i in keep]}
    for k, vals in h.items():
        if k != "time" and any(vals[i] is not None for i in keep):
            slim[k] = [rnd(vals[i]) for i in keep]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump({"run": run.strftime("%Y-%m-%dT%H:%M:%SZ"), "latitude": d.get("latitude"),
                   "longitude": d.get("longitude"), "saved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                   "hourly": slim}, f, separators=(",", ":"))
    return f"{key}: saved {run:%d/%HZ} ({len(keep)} times, {os.path.getsize(path) // 1024} KB)"


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    index = {}
    for key in MODELS:
        try:
            print(save_run(out, key))
        except Exception as e:  # noqa: BLE001 - one model failing must not stop the others
            print(f"{key}: ERROR {e}")
        folder = os.path.join(out, key)
        files = sorted(os.listdir(folder), reverse=True) if os.path.isdir(folder) else []
        if key in SYNOPTIC_ONLY:
            for f in [f for f in files if int(f[8:10]) % 6]:
                os.remove(os.path.join(folder, f))
            files = [f for f in files if int(f[8:10]) % 6 == 0]
        keep_n = KEEP
        for old in files[keep_n:]:
            os.remove(os.path.join(folder, old))
        index[key] = [f"{f[:4]}-{f[4:6]}-{f[6:8]}T{f[8:10]}:00:00Z" for f in files[:keep_n]]
    with open(os.path.join(out, "index.json"), "w") as f:
        json.dump({"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "runs": index}, f, indent=1)


if __name__ == "__main__":
    main()
