# Permit Wait Tracker: DOB NOW Build Job Application Filings (w9ak-ipjd). Inputs are SoQL results saved as JSON, pulled Dec 8, 2026.
# Window: jobs filed Jul 1, 2024 to Jun 30, 2025, so every job has had at least 17 months to get a permit.
# First filing of each job only (job_filing_number ending in I1; later amendments are left out).
# Housing-scale jobs only: New Building, Alteration CO, and ALT-CO (new building with existing elements).
#   cd.json permitted : per community board, $select=count(*),median(date_diff_d(first_permit_date,filing_date)),median(date_diff_d(approved_date,filing_date)) with first_permit_date not null AND job_filing_number like '%I1'
#   cd.json no_permit : per community board, count(*) with first_permit_date is null
#   status.json       : filing_status of the jobs with no permit yet
#   other.json review : filing_review_type x job_type medians (all job types, same window)
#   other.json years  : median days filing to first permit by filing year 2021-2024 (older years are complete)
import json, os, sys
D = sys.argv[1]
sys.path.insert(0, os.path.dirname(D.rstrip("/")))
from common import NAMES, BORO, LABEL
CODE = open(__file__).read()
cd = json.load(open(f"{D}/cd.json")); other = json.load(open(f"{D}/other.json"))
rows = []
for c, name in NAMES.items():
    n, p, a = cd["permitted"][c]; nop = cd["no_permit"].get(c, 0)
    rows.append({"district": c, "label": LABEL(c), "name": name, "borough": BORO[c[0]], "filed": n + nop, "permitted": n,
                 "permit_pct": round(n / (n + nop) * 100, 1), "days_to_permit": p, "days_to_approval": a, "days_after_approval": round(p - a, 1), "small_sample": n < 20})
rows.sort(key=lambda r: (r["small_sample"], -r["days_to_permit"]))
for i, r in enumerate(rows): r["rank"] = i + 1
# Plain-English meaning of each status, drafted by Claude for residents and small builders. A DOB reviewer should check these before public use.
PLAIN = {
    "Objections": ("The plan examiner found problems in the plans. The architect or engineer must fix them and resubmit.", "Answer every objection, then book a meeting with the examiner if it is unclear."),
    "Approved, permit not pulled": ("The plans are approved, but nobody has asked for the work permit yet.", "The owner or contractor must show insurance and pay fees, then pull the permit."),
    "Filing Withdrawn": ("The applicant pulled the job back. Work will not happen under this filing.", "Nothing, unless the owner files again."),
    "Plan Examiner Review": ("A DOB plan examiner is reviewing the plans right now.", "Wait for approval or objections."),
    "Incomplete": ("The filing is missing documents or signatures, so review has not started.", "Upload the missing items in DOB NOW."),
    "On Hold \u2013 Administrative Action": ("DOB has paused the job for an administrative reason, such as an audit or unpaid fees.", "Contact DOB to learn what clears the hold."),
}
status = [{"status": s, "jobs": n, "plain": PLAIN[s][0], "next_step": PLAIN[s][1]} for s, n in json.load(open(f"{D}/status.json"))]
review = [{"review": r, "job_type": j, "jobs": n, "days_to_permit": p, "days_to_approval": a, "key": r + " / " + j} for r, j, n, p, a in other["review"]]
years = [{"year": str(y), "job_type": j, "days_to_permit": d} for y, j, d in other["years"]]
meta = [{"label": "build.py", "value": CODE, "type": "code", "lang": "python"},
        {"label": "Input", "value": "NYC Open Data: DOB NOW: Build – Job Application Filings (w9ak-ipjd). Pulled Dec 8, 2026."}]
os.makedirs(f"{D}/out", exist_ok=True)
for nm, r in [("districts", rows), ("status", status), ("review", review), ("years", years)]:
    json.dump({"rows": r, "meta": meta}, open(f"{D}/out/{nm}.json", "w"))
print(rows[:4], rows[-3:])
tp = sum(r["permitted"] for r in rows); tf = sum(r["filed"] for r in rows); print(tp, tf, tp / tf)
