# Heat Season Tenant Watch

A public sector portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/BEqfTVY5ALgNxcLZZmaWcp

## What it does
Finds the buildings where tenants keep calling about no heat, so HPD inspectors can go there first.

## Key finding
65,089 heat complaints in Oct and Nov 2026, down 18.4% from 2025. The top 30 buildings made 7.5% of all complaints.

## Data
311 heat and hot water complaints; HPD data. Pulled Dec 8, 2026. The saved query results are in this folder, so the build runs offline.

## Method
Monthly heat complaints Oct 2023 to Nov 2026, this season by district, and the top 30 buildings this season vs the same weeks last year. Repeat buildings get a 1.5x priority boost.

## The AI part
Claude writes a 3-line inspector brief per building. Every number is checked against the data.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
```
