"""Speed Hump Request Explainer: what DOT decides on resident speed hump requests, and why, in plain words.

Unit = one request (distinct projectcode). One request can cover many blocks, and SRTS keeps one row per block,
so block counts (5,482 rows) are higher than request counts (2,994). Window: requests made Jan 1, 2025 to Dec 13, 2026.
Inputs are saved SoQL results from SRTS (9n6h-pt9g), see inputs.json. Runs offline.
"""
import json, pathlib, sys
H = pathlib.Path(__file__).parent
sys.path[:0] = [str(H), str(H.parent)]
from common import NAMES, BORO
import explainer

I = json.loads((H / "inputs.json").read_text())
S = json.loads((H / "samples.json").read_text())
SRC = (H / "build.py").read_text()
meta = [{"label": "build.py", "value": SRC, "type": "code", "lang": "python"},
        {"label": "Input", "value": f"{I['dataset_name']} ({I['dataset']}), requests made {I['window']['from']} to {I['window']['to']}, pulled {I['pulled']}."}]
group_of = {s: g for g, l in I["groups"].items() for s in l}
pct = lambda a, b: None if not b else round(a / b * 100, 1)
out = lambda name, rows: (H / "out" / name).write_text(json.dumps({"rows": rows, "meta": meta}, indent=1))

# 1. Outcomes
tot = I["totals"]["requests"]
oc = {g: sum(I["status"][s] for s in l) for g, l in I["groups"].items()}
assert sum(oc.values()) == tot
decided = oc["No"] + oc["Yes"]
out("outcomes.json", [{"outcome": g, "requests": n, "share": pct(n, tot), "share_of_decided": pct(n, decided) if g in ("No", "Yes") else None} for g, n in oc.items()])

# 2. Denial reasons, grouped into plain reasons. A request can carry more than one reason, so shares can add past 100.
agg = {}
for code, p, n in I["reasons"]:
    r = explainer.reason(code)
    a = agg.setdefault(r["key"], {"key": r["key"], "reason": r["title"], "requests": 0, "blocks": 0, "send": r["send"],
                                  "reply": r["reply"], "next": r["next"], "rule": r["rule"], "dot_codes": []})
    a["requests"] += p; a["blocks"] += n; a["dot_codes"].append(code or "(blank)")
rs = sorted(agg.values(), key=lambda a: -a["requests"])
for a in rs:
    a["share"] = pct(a["requests"], oc["No"])
    a["dot_codes"] = " | ".join(a["dot_codes"])
out("reasons.json", rs)

# 3. Boroughs
bo = {}
for b, s, p in I["borough"]:
    d = bo.setdefault(b, {"borough": b, "requests": 0, "No": 0, "Yes": 0, "Still open": 0, "Closed another way": 0})
    d["requests"] += p; d[group_of[s]] += p
brows = [{"borough": d["borough"], "requests": d["requests"], "no": d["No"], "yes": d["Yes"], "open": d["Still open"],
          "yes_rate": pct(d["Yes"], d["No"] + d["Yes"])} for d in bo.values()]
out("boros.json", sorted(brows, key=lambda r: -r["yes_rate"]))

# 4. Community districts. Codes outside the 59 districts (parks, airports) are left out.
drows = []
for cb, n in I["cb_all"].items():
    if cb not in NAMES:
        continue
    y, no = I["cb_yes"].get(cb, 0), I["cb_no"].get(cb, 0)
    drows.append({"cd": cb, "district": NAMES[cb], "borough": BORO[cb[0]], "requests": n, "no": no, "yes": y,
                  "yes_rate": pct(y, y + no), "small_sample": (y + no) < 20})
out("districts.json", sorted(drows, key=lambda r: (-r["requests"])))

# 5. Requests per month (December 2026 is partial and left out)
out("monthly.json", [{"month": m, "requests": n} for m, n in I["monthly"] if m < "2026-12"])

# 6. Plain replies for real denied requests, built by rules (no AI)
ex = []
for q in S["requests"]:
    L = explainer.letter(q)
    ex.append({"projectcode": q["projectcode"], "street": explainer.title(q["onstreet"]), "borough": q["borough"], "blocks": len(q["blocks"]),
               "dot_codes": " | ".join(sorted({c or "(blank)" for _, _, c in q["blocks"]})), "reasons": " | ".join(L["reasons"]),
               "status": L["status"], "letter": L["text"], "held": " ".join(h["next"] for h in L["held"])})
out("examples.json", ex)

ready = sum(a["requests"] for a in rs if a["send"] == "ready")
print(f"requests {tot}, no {oc['No']}, yes {oc['Yes']}, yes rate {pct(oc['Yes'], decided)}%, top reason {rs[0]['reason']} {rs[0]['share']}%, "
      f"held no-reason {agg['no_reason']['requests']} ({agg['no_reason']['share']}%)")
