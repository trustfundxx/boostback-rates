#!/usr/bin/env python3
"""Build history.json: each store's usual rate per program (median of the last 60 days of rates.json in git).
The app compares today's rate to the usual one to spot bonus days. Run from the repo root."""
import json, subprocess, statistics, datetime, sys

DAYS = 60
since = (datetime.date.today() - datetime.timedelta(days=DAYS)).isoformat()
log = subprocess.run(["git", "log", "--since=" + since, "--format=%H", "--", "rates.json"],
                     capture_output=True, text=True, check=True).stdout.split()
seen = {}
for sha in log:
    try:
        d = json.loads(subprocess.run(["git", "show", sha + ":rates.json"], capture_output=True, text=True, check=True).stdout)
    except Exception:
        continue
    for store, progs in (d.get("stores") or {}).items():
        for pid, e in (progs or {}).items():
            b = (e or {}).get("base")
            if isinstance(b, (int, float)) and b > 0 and not (e or {}).get("flat"):
                seen.setdefault(store, {}).setdefault(pid, []).append(float(b))

usual = {}
for store, progs in seen.items():
    for pid, vals in progs.items():
        if len(vals) >= 3:  # need a few snapshots before calling anything "usual"
            usual.setdefault(store, {})[pid] = round(statistics.median(vals), 2)

out = {"generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
       "days": DAYS, "snapshots": len(log), "usual": dict(sorted(usual.items()))}
open("history.json", "w").write(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print("history.json: %d snapshots, %d stores" % (len(log), len(usual)), file=sys.stderr)
