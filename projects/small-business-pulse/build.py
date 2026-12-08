"""Small Business Pulse: new DCWP licenses as a monthly signal of business activity.
Flags license types whose change comes from a rule change, so they don't read as real growth."""
import json, pathlib
H = pathlib.Path(__file__).parent
I = json.loads((H / "inputs.json").read_text())
SRC = (H / "build.py").read_text()
meta = {"now": I["now_window"], "prev": I["prev_window"], "code": SRC}
pct = lambda a, b: None if not b else round((a - b) / b * 100, 1)
cat = [{"category": c, "now": a, "prev": b, "change_pct": pct(a, b), "rule_change": c in I["rule_change"], "note": I["rule_change"].get(c)} for c, a, b in I["category"]]
(H / "out/categories.json").write_text(json.dumps({"rows": cat, "meta": meta}))
(H / "out/boros.json").write_text(json.dumps({"rows": sorted([{"boro": c, "now": a, "prev": b, "change_pct": pct(a, b)} for c, a, b in I["boro"]], key=lambda r: -r["change_pct"]), "meta": meta}))
(H / "out/monthly.json").write_text(json.dumps({"rows": [{"month": m, "licenses": n} for m, n in I["monthly"]], "meta": meta}))
tot = sum(I["prev_status"].values())
st = [{"status": k, "licenses": v, "share": round(v / tot * 100, 1)} for k, v in I["prev_status"].items()]
(H / "out/status.json").write_text(json.dumps({"rows": st, "meta": meta}))
like = [r for r in cat if not r["rule_change"]]
print(sum(r["now"] for r in like), sum(r["prev"] for r in like), pct(sum(r["now"] for r in like), sum(r["prev"] for r in like)), tot)
