# Speed Hump Request Explainer

A portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/7P9E9uQE8BmeEcHNqz4DuJ

## What it does
Shows what DOT decides when New Yorkers ask for a speed hump, and turns each coded denial reason into a plain reply a resident can understand, with a next step.

## Key findings
- Since Jan 2025 residents made 2,994 requests. DOT said no to 2,620 and yes to 136, a 4.9% yes rate.
- 95.2% of the no's give one reason: 85 out of 100 drivers on the block were under 30 mph.
- 175 no's (6.7%) have no clear reason recorded ("other", blank, "See data information above or below"). Those residents get no useful answer today.
- Requests are up 47.6% in Jan to Nov 2026 vs the same months of 2025.
- Staten Island has the highest yes rate (12.0%), Manhattan the lowest (1.9%). Since nearly all no's are about speed, this mostly shows where drivers go fast.

## Data
DOT Speed Reducer Tracking System, SRTS (9n6h-pt9g), updated daily. Pulled Dec 15, 2026. The saved query results are in `inputs.json` and `samples.json`, so the build runs offline. SRTS keeps one row per block, so we count distinct request codes (2,994 requests, 5,482 block rows).

## How it works
- `replies.json`: one plain reply, next step and DOT rule for every denial code. Drafted with Claude from DOT's [Traffic Calming Design Guidelines](https://www.nyc.gov/html/dot/html/pedestrians/traffic-calming.shtml), to be approved once by staff.
- `explainer.py`: `letter(request)` groups a request's blocks by reason and builds the reply with no AI. Codes with no clear reason, new codes, or codes that contradict the decision are held for staff, never guessed. `polish(request)` optionally asks Claude to rewrite a ready reply, and rejects it if it adds a number or drops the street or request number.
- `build.py`: writes `out/*.json` for the dashboard.

## Responsible AI
Rules first, AI second. A person sends every reply. No personal data (SRTS has no requester names). Unclear cases are held, not guessed.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
pytest ../../tests/test_speed_hump.py
```
