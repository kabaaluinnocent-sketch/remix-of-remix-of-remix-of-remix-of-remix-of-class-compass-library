# Explicit YouTube review exclusions — 13 December 2026

The user approved excluding the 48 reviewed Beta YouTube records. Their original audit classified 47 as repeated HTTP 403 and one malformed, concatenated URL as repeated HTTP 400. These are approved catalog exclusions, not proof of private videos, disabled embedding or confirmed deletion.

Exactly 48 records were removed from the 60,195-record catalog, leaving 60,147 records and all 462 available Beta YouTube records. The earlier 82 Google exclusions were already applied; no further Google records were removed. All 4,398 available Google records, four Google timeouts and 55,283 unaudited non-Google/non-YouTube records remain.

- `removed-records.json` contains complete original items, category, original position and audit evidence.
- `catalog-snapshot.json.gz` contains the complete catalog before this operation, verified against the original Google snapshot minus its 82 archived exclusions. YouTube statuses remain in the original `../youtube-health-20261213/results.json`.
- `summary.json` records the exact exclusion counts and 47 valid video IDs; the malformed URL is not converted into a guessed valid ID.
- `src/data/freshflix/youtube-exclusions.json` prevents valid excluded IDs from returning through either Beta or Glorious sources when lessons regenerate.

The refreshed Fresh TV collection has 2,444 unique lessons, including the historical Glorious catalog; this is distinct from the 462 available Beta YouTube records.

For restoration, review the archived evidence, reinsert each original item into its category near its recorded position after checking for duplicates, and update category counts. Remove only newly approved restored IDs from the Fresh TV exclusion list, then run `python3 scripts/build-educational-videos.py` and `bun scripts/build-beta-site-menu.ts`. Do not reuse the old audit against a changed catalog.

Combined audit arithmetic: 510 + 4,484 = 4,994 checked records; 4,860 available + 130 approved exclusions + four retained Google timeouts = 4,994. HTTP endpoint availability does not guarantee complete playback or document integrity.