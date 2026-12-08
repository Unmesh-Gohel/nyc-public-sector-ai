# City Contract Explainer

A public sector portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/Nz2Rw9ZxYoQTk976bqz7or

## What it does
Explains how the city buys: who gets contracts, how vendors were picked, and which bids are open now.

## Key finding
$34.4B awarded. About 45% of the dollars went through open competition. Renewals were the largest group.

## Data
City Record Online (dg92-zbpx). Pulled Dec 8, 2026. The saved query results are in this folder, so the build runs offline.

## Method
3,361 award notices from Dec 2025 to Nov 2026, grouped by selection method, category and agency. Open solicitations as of Dec 8, 2026.

## The AI part
Claude turns each long bid notice into 4 lines a small business can act on. Staff names, phones and emails are stripped first.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
```
