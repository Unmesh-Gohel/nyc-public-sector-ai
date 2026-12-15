import json, pathlib, sys
P = pathlib.Path(__file__).parents[1] / "projects" / "vision-zero-fix-tracker"
sys.path.insert(0, str(P))
import tracker  # noqa: E402
from nycps.guardrails import unsupported_numbers  # noqa: E402

X = tracker.intersections()
B = tracker.before_after()


def test_every_intersection_gets_one_status_and_a_next_step():
    ok = {"No fix on record", "Recent fix", "Older fix, still dangerous"}
    for r in X:
        assert r["status"] in ok, r["name"]
        assert r["next_step"]
        assert (r["fix_year"] is None) == (r["status"] == "No fix on record")


def test_ranking_is_by_people_walking_or_biking_hurt():
    v = [r["walk_bike_hurt"] for r in X]
    assert v == sorted(v, reverse=True)
    assert [r["rank"] for r in X] == list(range(1, len(X) + 1))


def test_counts_add_up_and_stay_below_the_city_total():
    city = tracker.recount()["ALL"]
    for r in X:
        assert r["hurt"] == r["injured"] + r["killed"]
        assert r["walk_bike_hurt"] == r["ped_hurt"] + r["bike_hurt"]
    assert sum(r["crashes"] for r in X) < city["n"]


def test_recent_fixes_are_not_judged_as_failures():
    for r in X:
        if r["fix_year"] and r["fix_year"] >= tracker.RECENT:
            assert r["status"] == "Recent fix"


def test_small_samples_are_not_given_a_verdict():
    for r in B:
        if r["before_hurt"] < tracker.MIN_BEFORE:
            assert r["verdict"] == "Too few to tell"
            assert not r["clear"]


def test_expected_uses_the_citywide_trend():
    r = next(r for r in B if r["before_hurt"] >= tracker.MIN_BEFORE)
    assert abs(r["expected_after"] - r["before_hurt"] * r["city_trend"]) < 0.1


def test_briefs_add_no_numbers_and_name_no_people():
    for r in X[:40]:
        f = tracker.facts(r)
        assert not unsupported_numbers(f, json.dumps(r) + tracker.WINDOW + " 35 meters")
        assert "driver" not in f.lower() and "victim" not in f.lower()


def test_ai_brief_is_checked_before_use(monkeypatch):
    """A fake model stands in for Claude, so this runs offline with no API key."""
    import types
    fake = types.ModuleType("nycps.ai")
    monkeypatch.setitem(sys.modules, "nycps.ai", fake)
    r = X[0]
    fake.draft = lambda kind, facts, **k: f"{r['name']} had 999 crashes."
    assert tracker.polish(r) is None
    fake.draft = lambda kind, facts, **k: f"{r['name']}: fixing it will prevent all crashes."
    assert tracker.polish(r) is None
    fake.draft = lambda kind, facts, **k: "A busy corner. Ask DOT to study it."
    assert tracker.polish(r) is None  # must name the intersection
    good = f"{r['name']} in {r['boro']}: {r['crashes']} crashes and {r['hurt']} people hurt or killed. {r['next_step']}"
    fake.draft = lambda kind, facts, **k: good
    assert tracker.polish(r) == good


def test_facts_handle_blank_values_from_pandas():
    r = dict(next(r for r in X if r["status"] == "No fix on record"))
    r.update(lpi=float("nan"), sip_point=float("nan"), sip_corridor=float("nan"))
    f = tracker.facts(r)
    assert "nan" not in f.lower()
