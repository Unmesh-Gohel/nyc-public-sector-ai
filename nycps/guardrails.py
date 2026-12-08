"""Guardrails for AI text that residents or staff will read.

1. Every number in the AI text must appear in the facts we gave it. If not, the text is rejected.
2. Personal contact details (emails, phone numbers) are removed before text goes to the model.
"""
import re

NUM = re.compile(r"(?<![\w.])[-+]?\$?\d[\d,]*(?:\.\d+)?%?")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}")


def _norm(tok: str) -> str:
    t = tok.replace("$", "").replace(",", "").rstrip("%")
    try:
        f = float(t)
    except ValueError:
        return t
    return str(int(f)) if f.is_integer() else str(f)


def numbers_in(text: str) -> set[str]:
    return {_norm(m) for m in NUM.findall(text)}


def unsupported_numbers(text: str, facts: str, allow: set[str] = frozenset({"1", "2", "3", "4"})) -> set[str]:
    """Numbers in `text` that do not appear in `facts`. Small counting words like 1-4 are allowed."""
    return numbers_in(text) - numbers_in(facts) - set(allow)


def scrub_pii(text: str) -> str:
    return PHONE.sub("[phone removed]", EMAIL.sub("[email removed]", text))
