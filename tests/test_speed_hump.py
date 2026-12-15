import json, pathlib, sys
P = pathlib.Path(__file__).parents[1] / "projects" / "speed-hump-request-explainer"
sys.path.insert(0, str(P))
import explainer  # noqa: E402
from nycps.guardrails import unsupported_numbers  # noqa: E402

I = json.loads((P / "inputs.json").read_text())
S = json.loads((P / "samples.json").read_text())


def test_every_dot_code_has_a_plain_reply_or_a_hold():
    for code, _, _ in I["reasons"]:
        r = explainer.reason(code)
        assert r["key"] != "unknown", code
        assert r["reply"] or r["send"] != "ready", code


def test_unknown_or_blank_codes_are_held_not_guessed():
    q = {"projectcode": "SR-X", "onstreet": "A STREET", "borough": "Bronx", "blocks": [["B", "C", "a code nobody has seen"]]}
    assert explainer.letter(q)["status"].startswith("Hold")
    q["blocks"] = [["B", "C", ""]]
    assert explainer.letter(q)["status"].startswith("Hold")


def test_letters_add_no_numbers():
    lib = json.dumps(json.loads((P / "replies.json").read_text()))
    for q in S["requests"]:
        L = explainer.letter(q)
        assert not unsupported_numbers(L["text"], lib + json.dumps(q) + f" {len(q['blocks'])} blocks"), q["projectcode"]


def test_request_outcomes_add_up():
    assert sum(I["status"].values()) == I["totals"]["requests"]
    assert set(I["status"]) == {s for l in I["groups"].values() for s in l}
