"""Build out/*.json for the Vision Zero Fix Tracker dashboard. Runs offline from inputs/."""
import json, pathlib, sys
H = pathlib.Path(__file__).parent
sys.path.insert(0, str(H))
import tracker as t  # noqa: E402

OUT = H / "out"
OUT.mkdir(exist_ok=True)


def save(name, rows, **meta):
    (OUT / name).write_text(json.dumps({"rows": rows, **meta}, indent=1))


def main():
    X = t.intersections()
    B = t.before_after()
    S = t.before_after_summary(B)
    city = t.recount()["ALL"]
    by = lambda k: {s: sum(r[k] == s for r in X) for s in ("No fix on record", "Recent fix", "Older fix, still dangerous")}
    summary = {"window": t.WINDOW, "checked": len(X), "status": by("status"),
               "top25_status": {s: sum(r["status"] == s for r in X[:25]) for s in by("status")},
               "list_crashes": sum(r["crashes"] for r in X), "list_walk_bike_hurt": sum(r["walk_bike_hurt"] for r in X),
               "list_killed": sum(r["killed"] for r in X),
               "city_crashes": city["n"], "city_walk_bike_hurt": city["pi"] + city["pk"] + city["ci"] + city["ck"], "city_killed": city["k"],
               "before_after": S}
    save("intersections.json", X, window=t.WINDOW)
    save("before_after.json", B, summary=S)
    save("summary.json", [summary])
    Y = t.city_years()
    save("city_trend.json", [{"year": y, **v} for y, v in sorted(Y.items())], note="2012 starts in July; 2026 is Jan to mid Dec")
    pick = [r for r in X if r["status"] == "No fix on record"][:10] + [r for r in X if r["status"] == "Older fix, still dangerous"][:5]
    save("briefs.json", [{"id": r["id"], "name": r["name"], "status": r["status"], "facts": t.facts(r)} for r in pick])
    print(f"vision-zero-fix-tracker: {len(X)} intersections, {len(B)} past projects")


if __name__ == "__main__":
    main()
