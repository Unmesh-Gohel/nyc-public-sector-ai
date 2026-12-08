# Permit Wait Tracker

A public sector portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** https://claude.ai/artifact/ReRz4pGwDkM7pYq4FgDott

## What it does
Shows how long housing jobs wait for a building permit, by neighborhood, and where stuck jobs sit.

## Key finding
Central Harlem waits 381 days. Self-certified new buildings get a permit in 64 days, full review takes 279.

## Data
DOB NOW: Build Job Application Filings (w9ak-ipjd). Pulled Dec 8, 2026. The saved query results are in this folder, so the build runs offline.

## Method
First filings only (job number ending I1), New Building and Alteration CO jobs filed Jul 2024 to Jun 2025, so each had 17+ months. Medians come from the city's own query engine.

## The AI part
Claude explains each DOB status in plain words with the next step. DOB staff approve each explanation once.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
```
