# Cron registry — cirno-lane

| job | id | schedule | kind | what it does | output |
|---|---|---|---|---|---|
| cirno-watch | 46f4bb6090f9 | every day 8am PT | no_agent script | Zenodo API diff on creator name "the claimant"; alerts only on NEW record ids | stdout → this thread; state in `hermes/scripts/cirno-watch-state.json` |

Notes:
- First tick seeds baseline silently; fire-path tested 2026-12-24 (dropped-id replay alert OK).
- Baseline already contains a 2020 record ("MODELING THE TRAJECTORY OF MOTION OF METALLIC AND ABRASIVE PARTICLES IN A WASHING GUTTER", id 3693758) — same creator-name match, consistent with external-claimant's mining/defence background; watch treats it as seen.
- X posting is NOT covered by this cron (anonymous X APIs login-walled). On-demand X check: BrowserOS search `https://x.com/search?q=from%3Aexternal-claimant` (skill browseros-neo-lane).
- Retire when the user says the lane is done.
