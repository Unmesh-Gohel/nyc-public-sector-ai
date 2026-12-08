import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).parents[1]


def test_all_builds_run_and_write_rows():
    subprocess.run([sys.executable, str(ROOT / "run_all.py")], check=True, capture_output=True)
    outs = list((ROOT / "projects").glob("*/out/*.json"))
    assert len(outs) >= 25
    for f in outs:
        d = json.loads(f.read_text())
        assert d["rows"], f


def test_no_personal_contact_fields_in_outputs():
    for f in (ROOT / "projects").glob("*/out/*.json"):
        t = f.read_text()
        for bad in ("contact_phone", "contact_name", "\"email\""):
            assert bad not in t, (f, bad)
