"""Turn DOT's coded speed hump denial reasons into a plain reply a resident can read.

The default path uses no AI: each code maps to a reply that DOT staff approve once (replies.json).
Codes with no clear reason, or that contradict the decision, are held for staff. They are never guessed.
Optional: Claude polishes a ready letter into a warmer reply, and guardrails check it.
"""
import json, pathlib
from collections import OrderedDict

H = pathlib.Path(__file__).parent
LIB = json.loads((H / "replies.json").read_text())["reasons"]
BY_CODE = {c: r for r in LIB for c in r["codes"]}
HOLD = {"staff_check", "staff_reason_needed"}


def reason(code: str | None) -> dict:
    """The library entry for a DOT code. Unknown codes are held for staff, like a missing reason."""
    code = (code or "").strip()
    if code in BY_CODE:
        return BY_CODE[code]
    return {"key": "unknown", "title": "Code not in the reply library", "send": "staff_check", "reply": "",
            "next": "This code is new. Staff must write and approve a plain reply for it first.", "rule": "", "codes": [code]}


KEEP = {"LIRR", "BQE", "EB", "WB", "NB", "SB", "FDR"}


def title(s: str) -> str:
    """MATTHEWS AVENUE -> Matthews Avenue. Keeps numbers and short codes like LIRR."""
    return " ".join(w if w in KEEP or w[:1].isdigit() else w.capitalize() for w in s.split())


def letter(req: dict) -> dict:
    """Build the reply for one request: {status, text, held, reasons}.

    req has projectcode, onstreet, borough, requestdate and blocks: [[from, to, code], ...].
    """
    groups = OrderedDict()
    for frm, to, code in req["blocks"]:
        r = reason(code)
        groups.setdefault(r["key"], (r, []))[1].append(f"{title(frm)} to {title(to)}")
    held = [r for r, _ in groups.values() if r["send"] in HOLD]
    ready = [(r, b) for r, b in groups.values() if r["send"] not in HOLD]
    n = len(req["blocks"])
    lines = [f"About your speed hump request {req['projectcode']} for {title(req['onstreet'])}, {req['borough']}.",
             f"DOT studied {n} block{'s' if n > 1 else ''}. The answer is no. Here is why."]
    for r, blocks in ready:
        lines.append(f"{title(req['onstreet'])}, {'; '.join(blocks)}: {r['reply']}")
        lines.append(f"What you can do: {r['next']}")
    status = "Ready to send" if not held else ("Hold: staff must add a reason" if any(r["send"] == "staff_reason_needed" for r in held) else "Hold: staff must check")
    return {"status": status, "text": "\n".join(lines), "held": [{"title": r["title"], "next": r["next"]} for r in held],
            "reasons": [r["title"] for r, _ in groups.values()]}


PROMPT_KIND = "speed_hump_reply"


def polish(req: dict) -> str | None:
    """Optional: Claude rewrites a ready letter so it reads warmly. Returns None if held or if a guardrail fails."""
    from nycps.ai import draft
    from nycps.prompts import PROMPTS, RULES
    PROMPTS.setdefault(PROMPT_KIND, RULES + " You rewrite a DOT reply to a resident who asked for a speed hump. Keep every reason and every next step. Do not add a reason, a promise or a date. Do not say sorry for DOT's rules. Under 150 words.")
    base = letter(req)
    if base["status"] != "Ready to send":
        return None
    text = draft(PROMPT_KIND, facts=base["text"])
    if text is None or title(req["onstreet"]).lower() not in text.lower() or req["projectcode"] not in text:
        return None
    return text
