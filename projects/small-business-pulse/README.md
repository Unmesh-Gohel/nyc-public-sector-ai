# Small Business Pulse

A public sector portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/JrDyBPwwnKjDND6FQuex1Y

## What it does
Tracks new business licenses as a monthly pulse, and separates real growth from new rules.

## Key finding
Like-for-like new licenses fell 2.3%. The raw rise comes from the new electronics license.

## Data
DCWP Issued Licenses (w7w3-xahh). Pulled Dec 8, 2026. The saved query results are in this folder, so the build runs offline.

## Method
New licenses Dec 2025 to Nov 2026 vs the year before, by type and borough. Types created or changed by rules are flagged.

## The AI part
Claude answers 'Which license do I need?' from the official list only, with a confidence level.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
```
