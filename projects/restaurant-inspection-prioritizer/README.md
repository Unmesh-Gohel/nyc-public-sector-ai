# Restaurant Inspection Prioritizer

A public sector portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/VJNQBYmngBizBqdpjjPVg7

## What it does
Shows where C grades cluster and proposes an open scoring rule to inspect the riskiest kitchens first.

## Key finding
2.4% of graded restaurants got a C. Queens has the highest C rate.

## Data
DOHMH Restaurant Inspection Results (43nn-pn8j). Pulled Dec 8, 2026. The saved query results are in this folder, so the build runs offline.

## Method
Distinct restaurants graded in 2026 by borough and cuisine, and the 10 most cited critical violations.

## The AI part
Claude writes fix-it lines for each violation in English, Spanish and Chinese. A native speaker approves them.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
```
