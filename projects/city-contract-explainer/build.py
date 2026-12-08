"""City Contract Explainer: turn City Record award notices into plain tables.
Inputs come from SoQL queries on dg92-zbpx (see README). Writes out/*.json."""
import json, pathlib
H = pathlib.Path(__file__).parent
I = json.loads((H / "inputs.json").read_text())
SRC = (H / "build.py").read_text()

# Plain-English meaning of each selection method. Drafted by Claude, to be checked by MOCS.
PLAIN = {
 "Renewal": ("Extend an existing contract", "The city keeps the same vendor for another term instead of re-bidding.", "No"),
 "Competitive Sealed Proposals/Pre-Qualified List": ("Best proposal, from a pre-approved list", "Only vendors already approved for this kind of work can compete. The city scores quality and price.", "Yes"),
 "Competitive Sealed Proposals": ("Best proposal (RFP)", "Anyone can apply. The city scores quality, experience and price, not price alone.", "Yes"),
 "Sole Source": ("Only one vendor can do it", "The city says just one vendor can provide this, so there is no competition.", "No"),
 "Competitive Sealed Bids": ("Lowest qualified bid", "Anyone can bid. The lowest price from a vendor who meets the rules wins.", "Yes"),
 "Negotiated Acquisition": ("Negotiated with a few vendors", "Used when a normal bid is not practical, like urgent or very specialized work. The city talks with one or a few vendors.", "Limited"),
 "Competitive Sealed Bids/Pre-Qualified List": ("Lowest bid, from a pre-approved list", "Only pre-approved vendors can bid. Lowest qualified price wins.", "Yes"),
 "M/WBE Noncompetitive Small Purchase": ("Small buy from a minority or woman owned business", "For smaller contracts the city can buy directly from a certified M/WBE without a formal bid.", "No"),
 "Intergovernmental Purchase": ("Buy off another government's contract", "The city uses a price already won by the state or federal government.", "Done elsewhere"),
 "Emergency Purchase": ("Emergency buy", "Used when there is a threat to life, safety or property and no time to bid.", "No"),
 "Other": ("Other method", "A method that does not fit the main groups. Read the notice for details.", "Varies"),
}
mrows = []
for m, n, amt in I["method"]:
    p = PLAIN.get(m)
    mrows.append({"method": m, "awards": n, "amount": round(amt), "share": round(amt / I["total"]["amount"] * 100, 1),
                  "plain_name": p[0] if p else None, "plain": p[1] if p else None, "competed": p[2] if p else None})
(H / "out/methods.json").write_text(json.dumps({"rows": mrows, "meta": {"window": I["window"], "code": SRC}}))
(H / "out/categories.json").write_text(json.dumps({"rows": [{"category": c, "awards": n, "amount": round(a)} for c, n, a in I["category"]], "meta": {"code": SRC}}))
(H / "out/agencies.json").write_text(json.dumps({"rows": [{"agency": c, "awards": n, "amount": round(a), "avg": round(a / n)} for c, n, a in I["agency"]], "meta": {"code": SRC}}))
(H / "out/top.json").write_text(json.dumps({"rows": [dict(zip(["request_id", "agency", "title", "method", "amount", "vendor"], r)) for r in I["top"]], "meta": {"code": SRC}}))
months = [f"{2024 + (11 + i) // 12}-{(11 + i) % 12 + 1:02d}" for i in range(24)]
mon = [{"month": m, "series": t, "notices": I["monthly"][t][i]} for t in I["monthly"] for i, m in enumerate(months)]
(H / "out/monthly.json").write_text(json.dumps({"rows": mon, "meta": {"code": SRC}}))
(H / "out/open.json").write_text(json.dumps({"rows": [{"category": c, "open": n} for c, n in I["open_solicitations"]], "meta": {"code": SRC}}))
comp = sum(r["amount"] for r in mrows if r["competed"] == "Yes")
print("total", I["total"], "competed share", round(comp / I["total"]["amount"] * 100, 1), months[0], months[-1])
