# Vision Zero Fix Tracker

A portfolio project by Unmesh Gohel. Built only on public NYC Open Data.

**Live dashboard:** [https://claude.ai/artifact/D2CN4VAPRTCjqAMVuAT3oe](https://claude.ai/artifact/D2CN4VAPRTCjqAMVuAT3oe)

## What it does
Two questions, one tool:
1. Which of the city's most dangerous intersections for people walking and biking still have **no safety fix on record**?
2. When DOT did fix an intersection, **did injuries go down** more than the citywide trend alone would explain?

## Key findings
- We checked 186 high-injury intersections. In 3 years (Dec 1, 2023 to Nov 30, 2026) they had 6,473 crashes and 2,268 people walking or biking hurt or killed. That is 5.3% of all such people in the city, at under 200 corners.
- 26 of them have no walk head start (leading pedestrian interval) and no DOT safety project on record. The top three: Pelham Parkway & White Plains Road (Bronx), Lefferts Blvd & Liberty Ave (Queens) and Ocean Pkwy & Neptune Ave (Brooklyn), with 17 people walking or biking hurt at each.
- 114 already got a fix before 2024 and still rank high. 66 of those only had a corridor project pass through, so they may need a fix aimed at the intersection itself.
- 46 got a fix in 2024 or later. Too soon to judge.
- Past fixes: of 181 DOT intersection projects finished 2017 to 2022, 64 had enough injuries to judge. Together they had 1,180 people hurt in the 3 years after, vs about 1,290 the citywide trend predicts. That is 8.6% fewer. 27 did better than expected (14 by a clear margin), 18 did worse (8 by a clear margin). The other 117 had too few injuries to tell.

## Data
All from NYC Open Data, pulled Dec 15, 2026. The saved query results are in `inputs/`, so the build runs offline.
- Motor Vehicle Collisions, crashes (h9gi-nx95), updated daily.
- DOT Leading Pedestrian Intervals (xc4v-ntf4), Street Improvement Projects: intersections (shr7-eqdc) and corridors (if4c-w48d), updated monthly.
- Borough and community district come from the nearest firehouse (FDNY firehouse list). Close to borders it can be off.

## How it works
- `tracker.py`, no AI:
  - `intersections()`: recounts crashes within 35 m of each intersection, ranks by people walking or biking hurt or killed, then matches fixes: walk head start within 40 m, DOT intersection project within 60 m, DOT corridor project crossing the corner. Each gets one status and a rule-based next step.
  - `before_after()`: for each DOT intersection project finished 2017 to 2022, people hurt within 75 m in the 3 years before vs the 3 years after (the finish year is skipped). "Expected" = before x the citywide change over the same years. Under 10 people hurt before = "Too few to tell". "Clear" = the gap is bigger than chance alone would usually make.
  - `facts(row)`: a short fact sheet for DOT staff or a community board.
- `polish(row)`, optional AI: Claude rewrites the fact sheet as a short brief. The brief is thrown out if it adds any number, drops the intersection name, or makes a claim like "will prevent" or blames anyone.
- `build.py`: writes `out/*.json` for the dashboard.

## Limits, read before you quote a number
- "No fix on record" means no record in these 3 DOT datasets. DOT may have done other work (new signals, signs, enforcement cameras) that these do not cover.
- Corridor projects can cover a whole avenue. A corridor that crosses a corner is not the same as a redesign of that corner.
- Regression to the mean: DOT fixes places right after a bad stretch, so some drop would happen anyway. The citywide trend adjustment does not remove this, so the 8.6% likely overstates the true effect.
- 2020 to 2022 had odd traffic (COVID). Projects whose before or after years include 2020 are harder to read.
- Crash locations are police-reported points. Some crashes have no location and are missed.

## Responsible AI
Rules first, AI second. The ranking, the statuses and the next steps use no AI. Claude only rewrites facts we already checked, and a person reviews every brief before it goes out. No personal data: crash records here have no names, and we never name drivers or people hurt.

## Run it
```
python ../../run_all.py      # rebuilds out/*.json for every project
pytest ../../tests/test_vision_zero.py
```
