"""Consumer Complaint Spike Finder: flag business types whose share of DCWP complaints jumped.
Spike index = share of complaints in the recent window / share in the 12-month base window.
Using shares (not raw counts) cancels the reporting lag in the newest months."""
import json, pathlib
H = pathlib.Path(__file__).parent
I = json.loads((H / "inputs.json").read_text())
SRC = (H / "build.py").read_text()
meta = {"recent": I["recent_window"], "base": I["base_window"], "code": SRC}
MONTHLY = dict(I["monthly"])
RT = MONTHLY["2026-09"] + MONTHLY["2026-10"]
BT = sum(v for k, v in MONTHLY.items() if "2025-09" <= k <= "2026-08")
MIN = 30
rows = []
for c, n in I["recent"].items():
    if c == "Other" or n < MIN or c not in I["base"]:
        continue
    b = I["base"][c]
    idx = (n / RT) / (b / BT)
    d = I["drivers"].get(c)
    rows.append({"category": c, "recent": n, "base": b, "recent_monthly": round(n / 2, 1), "base_monthly": round(b / 12, 1),
                 "index": round(idx, 2), "flag": "Spike" if idx >= 1.5 else ("Down" if idx <= 0.67 else "Normal"),
                 "top_code": d[0] if d else None, "top_code_n": d[1] if d else None, "note": d[2] if d else None})
rows.sort(key=lambda r: -r["index"])
(H / "out/spikes.json").write_text(json.dumps({"rows": rows, "meta": meta}))
(H / "out/monthly.json").write_text(json.dumps({"rows": [{"month": k, "complaints": v, "partial": k == "2026-10"} for k, v in I["monthly"]], "meta": meta}))
tot = sum(v for _, v in I["outcomes"])
(H / "out/outcomes.json").write_text(json.dumps({"rows": [{"result": k, "complaints": v, "share": round(v / BT * 100, 1), "missing_info": k in ("Requested Information Not Provided", "Insufficient Info Received")} for k, v in I["outcomes"]], "meta": {**meta, "base_total": BT}}))
print(RT, BT, [(r["category"], r["index"], r["flag"]) for r in rows][:6], round(8817 / BT * 100, 1), round(1629 / BT * 100, 1))
