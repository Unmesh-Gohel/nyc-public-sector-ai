# 311 Service Gap Finder

A public sector portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/2KzVFR1HsfkXmk4skNdVdb

## What it does
Shows which neighborhoods have the most 311 requests still open, by agency, and what 311 closing messages really mean.

## Key finding
471,071 requests, 39,477 still open (8.4%). Queens 1 is worst at 17.3%.

## Data
311 Service Requests (erm2-nwe9). Pulled Dec 8, 2026. The saved query results are in this folder, so the build runs offline.

## Method
Counts of requests created Aug 1 to Oct 31, 2026 for HPD, DOT, DEP, DSNY, Parks and DOB, per community district, and how many are still open. The 45 most common October closing messages were grouped into 8 plain outcomes.

## The AI part
Claude labels each closing message (Fixed, Could not get access, Referred...). Only 14% of closed requests clearly say the problem was fixed.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
```
