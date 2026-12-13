# Teacher.ac harvest verification

Scope: Teacher.ac only; ELearn Uganda excluded by the owner.

- Both Ugandan indices fetched; 67 assigned source pages fetched with no failures.
- 3,748 unique public upload links imported into 24 categories; 3,756 source links collapsed to 3,748 placements.
- Mixed Primary resources remain in `primary-general` (3,421); mixed O-Level resources remain in `olevel-general` (79). Explicit P1–P7 pages and Top Class retain their source assignments.
- `https://teacher.ac/o-level-resources-set-2/` contained no direct document links; recorded in `summary.json`, not treated as deleted.
- Existing category rows preserved byte-for-data, every category index count checked against its rows.
- Cached harvest produced identical counts. A repeat import added zero rows and skipped all 3,748 existing placements.
- One streamed range response from each of 24 categories succeeded with HTTP 206 and document content types; details in `file-checks.json`. This is sample verification, not a complete availability audit of all links.
- 12 focused Python harvest/import tests passed.
- Full Vitest suite: 107 files passed, 725 tests passed, 4 skipped.
- Broad Python discovery ran 51 tests with two pre-existing import errors: absent `scripts/bake_page_items.py` and `scripts/repair_document_links.py`; unrelated tests were not changed.
- Playwright at 1280×1800 and 360×800 verified Top Class counts, a complete 256,302-byte PDF download, a rendered PDF page in vertical reading mode, a complete Word download with ZIP signature, original Word controls, mixed Primary counts and search, and no horizontal page overflow.
- Existing optional direct file-size HEAD probes are rejected by Teacher.ac CORS in the browser. Actual reading and downloads use the allowlisted same-origin stream and succeeded. No media or document permissions were bypassed.
- Platform build checks reported `build OK` after the changes.

The fixed snapshot follows the existing catalog architecture. If harvests become an ongoing growing collection, store catalog records outside code rather than expanding bundled JSON indefinitely.