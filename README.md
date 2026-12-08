# NYC Public Sector AI Portfolio

Seven projects built on NYC Open Data, by Unmesh Gohel. Each one asks a real question a city agency cares about, answers it with public data, and shows where AI can save staff time or help residents, with clear guardrails.

| Project | What it does | Live |
|---|---|---|
| [311 Service Gap Finder](projects/311-service-gap-finder) | Shows which neighborhoods have the most 311 requests still open, by agency, and what 311 closing messages really mean. | [Dashboard](https://claude.ai/artifact/2KzVFR1HsfkXmk4skNdVdb) |
| [Heat Season Tenant Watch](projects/heat-season-tenant-watch) | Finds the buildings where tenants keep calling about no heat, so HPD inspectors can go there first. | [Dashboard](https://claude.ai/artifact/BEqfTVY5ALgNxcLZZmaWcp) |
| [Permit Wait Tracker](projects/permit-wait-tracker) | Shows how long housing jobs wait for a building permit, by neighborhood, and where stuck jobs sit. | [Dashboard](https://claude.ai/artifact/ReRz4pGwDkM7pYq4FgDott) |
| [City Contract Explainer](projects/city-contract-explainer) | Explains how the city buys: who gets contracts, how vendors were picked, and which bids are open now. | [Dashboard](https://claude.ai/artifact/Nz2Rw9ZxYoQTk976bqz7or) |
| [Restaurant Inspection Prioritizer](projects/restaurant-inspection-prioritizer) | Shows where C grades cluster and proposes an open scoring rule to inspect the riskiest kitchens first. | [Dashboard](https://claude.ai/artifact/VJNQBYmngBizBqdpjjPVg7) |
| [Consumer Complaint Spike Finder](projects/consumer-complaint-spike-finder) | Flags business types whose share of consumer complaints suddenly jumps, and explains why. | [Dashboard](https://claude.ai/artifact/RLE6cVoCipQUSKg2zvU5SX) |
| [Small Business Pulse](projects/small-business-pulse) | Tracks new business licenses as a monthly pulse, and separates real growth from new rules. | [Dashboard](https://claude.ai/artifact/JrDyBPwwnKjDND6FQuex1Y) |

## How it is built
- `projects/<name>/` holds the saved query results (`inputs.json` and friends), a `build.py`, and the `out/` files each dashboard reads. Each output file carries the code that made it.
- `nycps/soql.py` is a small NYC Open Data client. It retries, and can query one borough at a time, because big city queries can time out.
- `nycps/ai.py` drafts plain-English text with Claude (`claude-opus-5-5`). `nycps/guardrails.py` checks it.
- `run_all.py` rebuilds everything. `pytest` runs the tests.

## Responsible AI, in every project
1. **Numbers are checked.** Any number in AI text must appear in the source data, or the text is thrown out and the original is shown.
2. **No personal data.** Phone numbers and emails are removed before text reaches the model. Outputs never include names or contact details.
3. **A person decides.** AI drafts, labels and flags. Staff approve plain-language text once and make every decision about people or businesses.
4. **Show the limits.** Each dashboard says what the data can't tell you, like reporting lag or rule changes.
5. **Fairness checks.** Results are shown for every borough and district, with small samples flagged.

## Setup
```
pip install -e .[dev]
ant auth login     # or set ANTHROPIC_API_KEY, only needed for nycps.ai
python run_all.py && pytest
```
