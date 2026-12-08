# Consumer Complaint Spike Finder

A public sector portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/RLE6cVoCipQUSKg2zvU5SX

## What it does
Flags business types whose share of consumer complaints suddenly jumps, and explains why.

## Key finding
Gym complaints hit 10x their usual share, mostly through the new Click to Cancel channel.

## Data
DCWP Consumer Complaints (nre2-6m2s). Pulled Dec 8, 2026. The saved query results are in this folder, so the build runs offline.

## Method
Each type's share of complaints in Sep-Oct 2026 vs the 12 months before. Shares cancel the lag in the newest month.

## The AI part
Claude writes a 5-line weekly spike memo for analysts. A second idea: an intake helper, since 39% of complaints close for missing info.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
```
