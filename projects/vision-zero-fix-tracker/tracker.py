"""Vision Zero Fix Tracker: which dangerous intersections still have no safety fix, and did past fixes work?

Everything here runs without AI. The saved query results in inputs/ make it run offline.
Optional: Claude turns one intersection's facts into a short plain brief, and guardrails check it.
"""
import csv, json, math, pathlib

H = pathlib.Path(__file__).parent
I = H / "inputs"
WINDOW = "Dec 1, 2023 to Nov 30, 2026"
LPI_M, SIP_POINT_M, BA_M = 40, 60, 75   # match distances in meters (SIP corridors use a ~45 m triangle server side)
RECENT = 2024                          # a fix from this year on is too new to judge
MIN_BEFORE = 10                        # fewer injuries than this before a fix: too few to tell
KEEP = {"FDR", "BQE", "JFK"}
SMALL = {"of", "the", "and"}


def meters(a, b, c, d):
    """Rough distance in meters between two lat/lon points (fine at city scale)."""
    return math.hypot((a - c) * 111_000, (b - d) * 84_000)


def title(s: str) -> str:
    """EASTERN PKWY & UTICA AVE -> Eastern Pkwy & Utica Ave."""
    out = []
    for n, w in enumerate(s.split()):
        lw = w.lower()
        out.append(w if w in KEEP or w[:1].isdigit() or w == "&" else lw if n and lw in SMALL else w.capitalize())
    return " ".join(out)


# ---------- inputs ----------
def candidates():
    """[(name, lat, lon)], index = candidate id."""
    return json.loads((I / "cands_dedup.json").read_text())


def recount():
    """{id: dict(n, i, k, pi, pk, ci, ck)} plus 'ALL' for the citywide total, same window."""
    out = {}
    for line in (I / "recount.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        f, *v = line.split("|")
        out[f] = dict(zip(("n", "i", "k", "pi", "pk", "ci", "ck"), map(int, v)))
    return out


def fixes():
    """{'lpi': {id: 'YYYY-MM-DD'}, 'sipc': {id: 'YYYY'}} from the server-side matches."""
    out = {"lpi": {}, "sipc": {}}
    for line in (I / "fixes.txt").read_text().splitlines():
        kind, js = line.split("|", 1)
        for k, v in json.loads(js).items():
            out[kind][int(k[1:])] = v
    return out


def sip_points():
    rows = []
    for line in (I / "sip_points.txt").read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        n, d, y, x = line.split("|")
        rows.append((n, d, float(y), float(x)))
    return rows


def city_years():
    rows = list(csv.DictReader((I / "city_years.txt").read_text().splitlines(), delimiter="|"))
    return {int(r["yr"]): {k: int(v) for k, v in r.items() if k != "yr"} for r in rows}


FIREHOUSES = json.loads((I / "firehouses.json").read_text())["rows"]


def district(lat, lon):
    """Community district of the nearest firehouse. An approximation, good for a borough filter."""
    f = min(FIREHOUSES, key=lambda r: meters(lat, lon, r["lat"], r["lon"]))
    return f["cd"]


# ---------- 1. dangerous intersections and their fixes ----------
def status_for(lpi, sip_pt, sip_corr):
    years = [int(lpi[:4])] if lpi else []
    years += [int(sip_pt[1][:4])] if sip_pt else []
    years += [int(sip_corr)] if sip_corr else []
    if not years:
        return "No fix on record", None
    y = max(years)
    return ("Recent fix" if y >= RECENT else "Older fix, still dangerous"), y


def next_step(row):
    """Rule-based next step. No AI."""
    s, y = row["status"], row["fix_year"]
    if s == "No fix on record":
        return "Ask DOT to study this intersection. No walk head start and no safety project are on record here."
    if s == "Recent fix":
        return f"Fixed in {y}. Too soon to judge. Check again after two full years of crash data."
    if row["sip_point"] or row["sip_corridor"]:
        return f"Got a DOT safety project by {y} and still ranks high. Ask DOT for a follow-up review."
    return f"Has a walk head start since {row['lpi'][:4]} but no street redesign on record. Ask DOT to study a redesign."


def intersections():
    C, R, F, S = candidates(), recount(), fixes(), sip_points()
    rows = []
    for cid, (name, lat, lon) in enumerate(C):
        r = R.get(str(cid), dict(n=0, i=0, k=0, pi=0, pk=0, ci=0, ck=0))
        near = [p for p in S if meters(lat, lon, p[2], p[3]) <= SIP_POINT_M]
        sip_pt = max(near, key=lambda p: p[1]) if near else None
        lpi, corr = F["lpi"].get(cid), F["sipc"].get(cid)
        status, fy = status_for(lpi, sip_pt, corr)
        cd = district(lat, lon)
        row = dict(id=cid, name=title(name), lat=lat, lon=lon, cd=cd, boro={"1": "Manhattan", "2": "Bronx", "3": "Brooklyn", "4": "Queens", "5": "Staten Island"}[cd[0]],
                   crashes=r["n"], injured=r["i"], killed=r["k"], ped_hurt=r["pi"] + r["pk"], bike_hurt=r["ci"] + r["ck"],
                   walk_bike_hurt=r["pi"] + r["pk"] + r["ci"] + r["ck"], hurt=r["i"] + r["k"],
                   lpi=lpi, sip_point=sip_pt[0] if sip_pt else None, sip_point_date=sip_pt[1] if sip_pt else None,
                   sip_corridor=int(corr) if corr else None, status=status, fix_year=fy)
        row["next_step"] = next_step(row)
        rows.append(row)
    rows.sort(key=lambda r: (-r["walk_bike_hurt"], -r["hurt"], -r["killed"], r["name"]))
    for n, r in enumerate(rows, 1):
        r["rank"] = n
    return rows


# ---------- 2. did past fixes work? ----------
def before_after():
    """DOT intersection projects finished 2017-2022: injuries 3 years before vs 3 years after,
    compared with what the citywide trend alone would predict. The finish year itself is skipped."""
    P = json.loads((I / "ba_projects.json").read_text())
    got = {}
    for r in csv.DictReader((I / "ba_results.csv").read_text().splitlines()):
        got[(int(r["f"]), r["p"])] = {k: int(r[k]) for k in ("n", "i", "k", "pi", "ci")}
    Y = city_years()
    zero = dict(n=0, i=0, k=0, pi=0, ci=0)
    rows = []
    for pid, (name, end, lat, lon) in enumerate(P):
        y = int(end[:4])
        b, a = got.get((pid, "b"), zero), got.get((pid, "a"), zero)
        cb = sum(Y[t]["injured"] for t in range(y - 3, y))
        ca = sum(Y[t]["injured"] for t in range(y + 1, y + 4))
        trend = ca / cb
        bh, ah = b["i"] + b["k"], a["i"] + a["k"]
        exp = bh * trend
        if bh < MIN_BEFORE:
            verdict = "Too few to tell"
        elif ah <= 0.8 * exp:
            verdict = "Fewer injuries than expected"
        elif ah >= 1.2 * exp:
            verdict = "More injuries than expected"
        else:
            verdict = "About as expected"
        clear = bh >= MIN_BEFORE and abs(ah - exp) > 2 * math.sqrt(max(exp, 1))  # rough Poisson check
        cd = district(lat, lon)
        rows.append(dict(id=pid, name=name, finished=end, year=y, lat=lat, lon=lon, cd=cd,
                         before_crashes=b["n"], after_crashes=a["n"], before_hurt=bh, after_hurt=ah,
                         before_walk_bike=b["pi"] + b["ci"], after_walk_bike=a["pi"] + a["ci"], killed_before=b["k"], killed_after=a["k"],
                         city_trend=round(trend, 3), expected_after=round(exp, 1),
                         vs_expected=round(ah / exp - 1, 3) if exp else None, verdict=verdict, clear=clear))
    return rows


def before_after_summary(rows):
    ok = [r for r in rows if r["verdict"] != "Too few to tell"]
    tot = lambda k: sum(r[k] for r in ok)
    out = {"projects": len(rows), "judged": len(ok), "too_few": len(rows) - len(ok),
           "before_hurt": tot("before_hurt"), "after_hurt": tot("after_hurt"), "expected_after": round(sum(r["expected_after"] for r in ok), 1)}
    out["vs_expected"] = round(out["after_hurt"] / out["expected_after"] - 1, 3)
    for v in ("Fewer injuries than expected", "About as expected", "More injuries than expected"):
        out[v] = sum(r["verdict"] == v for r in ok)
        out[v + " (clear)"] = sum(r["verdict"] == v and r["clear"] for r in ok)
    return out


# ---------- 3. a brief for DOT staff or a community board ----------
def _has(v) -> bool:
    """True for a real value. False for None, blank or NaN (pandas turns None into NaN)."""
    return v is not None and v == v and v != ""


def facts(row) -> str:
    """Plain facts for one intersection. Every number here comes from the data."""
    row = {k: (v if _has(v) else None) for k, v in row.items()}
    L = [f"Intersection: {row['name']}, {row['boro']}.",
         f"Rank {row['rank']} of the high-injury intersections we checked, by people walking or biking who were hurt.",
         f"From {WINDOW}: {row['crashes']} crashes within 35 meters. {row['hurt']} people hurt or killed, "
         f"including {row['ped_hurt']} people walking and {row['bike_hurt']} people on bikes. {row['killed']} killed."]
    if row["sip_corridor"]:
        row["sip_corridor"] = int(row["sip_corridor"])
    if row["lpi"]:
        L.append(f"Walk head start (leading pedestrian interval) on record since {row['lpi']}.")
    if row["sip_point"]:
        L.append(f"DOT safety project on record: {row['sip_point']}, finished {row['sip_point_date']}.")
    if row["sip_corridor"]:
        L.append(f"A DOT corridor safety project from {row['sip_corridor']} touches this intersection.")
    if row["status"] == "No fix on record":
        L.append("No walk head start and no DOT safety project are on record here.")
    L.append(f"Suggested next step: {row['next_step']}")
    return "\n".join(L)


PROMPT_KIND = "vision_zero_brief"
BANNED = ("guarantee", "will prevent", "will save", "caused by", "fault", "reckless")


def polish(row) -> str | None:
    """Optional: Claude rewrites the facts as a short brief. None if a guardrail fails."""
    from nycps.ai import draft
    from nycps.prompts import PROMPTS, RULES
    PROMPTS.setdefault(PROMPT_KIND, RULES + " You write a short brief about one NYC intersection for DOT staff or a community board. "
                       "Use only the facts given. Keep every number exactly. Do not add a cause, a blame, a promise or a new fix. "
                       "Keep the suggested next step. Plain words, under 120 words.")
    text = draft(PROMPT_KIND, facts=facts(row))
    if text is None:
        return None
    from nycps.guardrails import unsupported_numbers
    if unsupported_numbers(text, facts(row)) or row["name"].split(" & ")[0].lower() not in text.lower():
        return None
    if any(b in text.lower() for b in BANNED):
        return None
    return text
