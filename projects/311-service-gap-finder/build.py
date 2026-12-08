# 311 Service Gap Finder: for six city agencies that fix physical problems (HPD, DOT, DEP, DSNY, Parks, DOB),
# how many 311 requests each community district made from Aug 1 to Oct 31, 2026, and how many are still open
# a month or more later. Plus what the closing message says happened, labeled into plain outcomes.
# Inputs are SoQL results saved as JSON (311 Service Requests, erm2-nwe9), run one borough at a time:
#   total.json : $select=community_board,count(*) $where=borough='X' AND agency in(...) AND created_date between '2026-08-01' and '2026-10-31T23:59:59' $group=community_board
#   open.json  : same, plus AND closed_date is null (pulled Dec 7-8, 2026)
#   agency.json: same two counts grouped by agency, citywide
#   resolutions.json: Oct 2026, $group=agency,resolution_description $order=count desc $limit=45, each closing message
#                     shortened and labeled with one outcome by Claude. Labels are kept beside the text so anyone can check them.
import json, os, sys
D = sys.argv[1]
sys.path.insert(0, os.path.dirname(D.rstrip("/")))
from common import NAMES, BORO, LABEL
CODE = open(__file__).read()
tot = json.load(open(f"{D}/total.json")); opn = json.load(open(f"{D}/open.json")); ag = json.load(open(f"{D}/agency.json"))
rows = []
for cd, name in NAMES.items():
    n, o = tot[cd], opn.get(cd, 0)
    rows.append({"district": cd, "label": LABEL(cd), "name": name, "borough": BORO[cd[0]], "requests": n, "open": o, "open_pct": round(o / n * 100, 1)})
rows.sort(key=lambda r: -r["open_pct"])
for i, r in enumerate(rows): r["rank"] = i + 1
AG = {"HPD": "Housing (HPD)", "DOT": "Transportation (DOT)", "DEP": "Environmental Protection (DEP)", "DSNY": "Sanitation (DSNY)", "DPR": "Parks (DPR)", "DOB": "Buildings (DOB)"}
agencies = [{"agency": a, "name": AG[a], "requests": ag["total"][a], "open": ag["open"].get(a, 0), "open_pct": round(ag["open"].get(a, 0) / ag["total"][a] * 100, 1)} for a in AG]
agencies.sort(key=lambda r: -r["open_pct"])
res = [{"id": i + 1, "agency": a, "agency_name": AG[a], "message": m, "requests": n, "outcome": o} for i, (a, m, n, o) in enumerate(json.load(open(f"{D}/resolutions.json")))]
meta = [{"label": "build.py", "value": CODE, "type": "code", "lang": "python"},
        {"label": "Input", "value": "NYC Open Data: 311 Service Requests from 2010 to Present (erm2-nwe9). Requests made Aug 1 to Oct 31, 2026; open status as of Dec 7, 2026."}]
os.makedirs(f"{D}/out", exist_ok=True)
json.dump({"rows": rows, "meta": meta}, open(f"{D}/out/districts.json", "w"))
json.dump({"rows": agencies, "meta": meta}, open(f"{D}/out/agencies.json", "w"))
json.dump({"rows": res, "meta": meta[:1] + [{"label": "Input", "value": "311 Service Requests (erm2-nwe9), October 2026, the 45 most common closing messages for the six agencies. Outcome labels written by Claude from the message text."}]}, open(f"{D}/out/outcomes.json", "w"))
print(rows[:5]); print(agencies)
