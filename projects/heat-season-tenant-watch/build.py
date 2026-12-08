# Heat Season Tenant Watch: 311 "HEAT/HOT WATER" complaints (311 Service Requests, erm2-nwe9).
# Inputs are SoQL results saved as JSON, pulled Dec 7-8, 2026:
#   monthly.json   : $select=date_trunc_ym(created_date),count(*) $where=complaint_type='HEAT/HOT WATER' AND created_date>='2023-10-01'
#   cd_season.json : this heat season so far (created_date>='2026-10-01'), count per community district
#   bldg_now.txt   : the 30 buildings with the most complaints this season (address|borough|district|count)
#   last.json      : the same 30 buildings, complaints in the same window last year (Oct 1 to Dec 7, 2025). Missing = 0.
# Priority score is simple on purpose, so an inspector can see why a building is on the list:
#   score = complaints this season, times 1.5 if the building also had 20+ complaints in the same weeks last year.
import json, os, sys
D = sys.argv[1]
sys.path.insert(0, os.path.dirname(D.rstrip("/")))
from common import NAMES, BORO, LABEL
CODE = open(__file__).read()
cd = json.load(open(f"{D}/cd_season.json")); last = json.load(open(f"{D}/last.json"))
months = json.load(open(f"{D}/monthly.json"))
for m in months:
    y, mo = int(m["month"][:4]), int(m["month"][5:])
    m["season"] = f"{y}-{str(y + 1)[2:]}" if mo >= 10 else f"{y - 1}-{str(y)[2:]}"
dist = [{"district": k, "label": LABEL(k), "name": NAMES[k], "borough": BORO[k[0]], "complaints": v} for k, v in cd.items()]
dist.sort(key=lambda r: -r["complaints"])
for i, r in enumerate(dist): r["rank"] = i + 1
bl = []
for line in open(f"{D}/bldg_now.txt"):
    a, b, d, n = line.strip().split("|"); n = int(n); p = last.get(a, 0)
    repeat = p >= 20
    why = [f"{n} complaints since Oct 1"]
    why.append(f"{p} in the same weeks last year" + (", a repeat problem" if repeat else ", mostly new this year"))
    tier = "Repeat, getting worse" if repeat and n > p else "Repeat" if repeat else "New this year"
    bl.append({"address": a.title(), "borough": b.title(), "district": d, "label": LABEL(d), "name": NAMES[d], "complaints": n, "last_year": p,
               "tier": tier, "score": round(n * (1.5 if repeat else 1.0)), "why": "; ".join(why)})
bl.sort(key=lambda r: -r["score"])
for i, r in enumerate(bl): r["priority"] = i + 1
meta = [{"label": "build.py", "value": CODE, "type": "code", "lang": "python"},
        {"label": "Input", "value": "NYC Open Data: 311 Service Requests (erm2-nwe9), complaint type HEAT/HOT WATER. Pulled Dec 7-8, 2026."}]
os.makedirs(f"{D}/out", exist_ok=True)
for name, rows in [("monthly", months), ("districts", dist), ("buildings", bl)]:
    json.dump({"rows": rows, "meta": meta}, open(f"{D}/out/{name}.json", "w"))
print(dist[:3]); print([(r["priority"], r["address"], r["score"], r["tier"]) for r in bl[:8]]); print(sum(cd.values()))
