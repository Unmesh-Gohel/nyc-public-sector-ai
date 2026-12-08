from nycps.guardrails import scrub_pii, unsupported_numbers


def test_numbers_must_come_from_facts():
    facts = "381 days in Central Harlem. Due 2026-12-10. $1,864,916,717 award."
    assert unsupported_numbers("Central Harlem waits 381 days.", facts) == set()
    assert unsupported_numbers("Award of $1,864,916,717.", facts) == set()
    assert unsupported_numbers("Central Harlem waits 400 days.", facts) == {"400"}


def test_pii_removed():
    s = scrub_pii("Call Jane at (212) 306-4531 or jane@agency.nyc.gov")
    assert "306-4531" not in s and "@" not in s
