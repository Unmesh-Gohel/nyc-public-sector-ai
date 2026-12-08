"""Draft plain-English text with Claude, then check it before anyone sees it.

Usage:
    from nycps.ai import draft
    text = draft("contract_notice", facts=notice_text)

Returns None when the draft fails a guardrail, so the caller shows the original text instead.
Set credentials with `ant auth login` or ANTHROPIC_API_KEY.
"""
from anthropic import Anthropic

from .guardrails import scrub_pii, unsupported_numbers
from .prompts import PROMPTS

MODEL = "claude-opus-5-5"
_client = None


def _c():
    global _client
    if _client is None:
        _client = Anthropic()
    return _client


def draft(kind: str, facts: str, max_tokens: int = 1024) -> str | None:
    facts = scrub_pii(facts)
    r = _c().beta.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=PROMPTS[kind],
        output_config={"effort": "low"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": facts}],
    )
    if r.stop_reason in ("refusal", "max_tokens"):
        return None
    text = "".join(b.text for b in r.content if b.type == "text").strip()
    if not text or unsupported_numbers(text, facts):
        return None
    return text
