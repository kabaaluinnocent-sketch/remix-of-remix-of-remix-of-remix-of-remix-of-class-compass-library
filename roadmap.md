# Server package size

- [x] Keep all 70 Beta category JSON files in static assets rather than server JavaScript; preserve every resource and category.
- [x] Verify the production server package below 64 MiB, 34 catalog regression tests, and desktop/360px reading, direct-document reloads, downloads and search.

# Teacher.ac Beta harvest

- [x] Capture a resumable snapshot of Teacher.ac's public Ugandan resources: 67 pages, 3,748 unique links; one empty O-Level page recorded separately.
- [x] Import 3,748 files without duplicates, add the Teacher.ac source group, and restrict preview/download access to its HTTPS uploads.
- [x] Verify 24 category file samples, 12 Python harvest/import tests, 725 Vitest tests (4 skipped), resumed harvest, repeat-import deduplication, and desktop/360px reading, downloads and search.

# Beta link health audit

- [x] Audit all 510 current Beta YouTube lesson links: 462 available, 47 repeated 403, one repeated 400; safe-pruning dry run found zero repeated 404/410 removals. Preserve all records, save audit evidence, and verify 17 Python and 24 catalog/menu tests.
- [x] Audit all 4,484 Google links without credentials: 4,398 available, 82 restricted, four timeouts; no confirmed missing.
- [x] Exclude exactly 82 audited Google access barriers with a restoration archive; retain four Google timeouts.
- [x] Exclude and archive the 48 explicitly approved YouTube review records; regenerate Beta counts/menu and Fresh TV snapshots without reintroducing excluded IDs.
- [x] Verify 35 Python safety/audit tests and 40 catalog/menu tests, exact preservation of all nonexcluded records and four Google timeouts, desktop available-lesson search, excluded lesson fallback, and the refreshed 360px collection.

# TutorView metadata recovery

- [x] Recover all 223 unlinked records with validated primary JSON decoding; retain the original report and recovery snapshot.
- [x] Append 208 distinct files, skip 15 duplicate placements, preserve all existing entries, and regenerate category counts and the Beta menu.
- [x] Verify recovery/import tests, menu coverage, desktop/phone listings, and the unavailable-file fallback.
- [ ] Restore the sampled Top Class Numbers PDF download (awaits TutorView fixing its public file endpoint, which returns “File not found”; retain the record without pruning).

# Additional Beta libraries

- [ ] Import ExoticNotes and TutorView into existing categories, preserving source metadata and separately retaining records without file links.
- [ ] Add both source-site menu groups and safe reader/download support.
- [ ] Verify import safety, catalog counts, menu pages, and real file access; save the changes.

- [x] Add a read-only, resumable checker with per-host pacing and conservative classifications.
- [x] Deliver the complete 39,885-document missing/review report without pruning during the audit.
- [x] Prune exactly 557 repeated-404/410 entries, retain 4,147 review entries, and rebuild Beta menus/counts and Fresh TV lessons.
- [x] Verify nine checker tests and a real three-link report: two available files and one repeated 404.

# Fresh TV educational videos

- [ ] Merge the historical Glorious lessons with Beta videos, preserving unique IDs and curriculum assignments.
- [ ] Add cascading level, class, subject and topic browsing to collections and lesson pages.
- [ ] Verify the merged catalog, filter history, shared playback and phone/desktop layouts.
- [x] Integrate 586 validated Beta YouTube lessons with level, class, and subject shelves.
- [x] Reuse Fresh TV cards, navigation and movie playback; verify desktop, phone, and 75 focused tests.

# Beta library access

- [ ] Extend safe same-origin file access and redirected filenames to Sharebility and Mukalele.
- [ ] Add redirected-file preview resolution, YouTube lesson controls, and Google usercontent links.
- [ ] Verify regression tests and real downloads/previews on desktop and phone.

# Google Drive document access

- [x] Include valid Google Drive and native Docs links in Beta listings, with provider previews and browser downloads.
- [x] Verify 97 focused tests and real Google document browsing on phone and desktop: the 56-page handwriting workbook previews and downloads successfully.

# Google Drive graduation dry run

- [ ] Classify every retained Google document by source class/resource type and description/title subject, with explicit fallbacks and no catalog changes.
- [ ] Verify the full placement set against the saved audit: 4,402 retained records (4,398 available and four review), with all non-Google providers untouched.
- [ ] Review exact class, subject, resource-type and fallback counts before any permanent integration.

# Asbat document access

- [x] Correct Office/archive response types and browser download types; replace unreliable Asbat embeds with original-file controls.
- [x] Verify 51 focused tests, real PowerPoint response headers and whole-file download, desktop/phone controls, and the full suite (643 passed, 4 skipped).

- [x] Fix PDF reading in both modes and whole-file downloads, including Office and archive files.
- [x] Verify 78 focused tests, real PDF reading on phone/desktop, and real PDF, Word and ZIP downloads.

# Homepage counters

- [x] Add reference-inspired counter cards below Radio and Fresh TV heroes.
- [x] Verify animated totals, reduced motion, phone layout, and the full test suite (584 passed, 4 skipped).
- [x] Confirm Fresh TV totals: owner chose actual catalog counts.
- [x] Replace Radio totals with catalog totals in Radio Stations, Songs, Musicians order.
- [x] Make every Radio and Fresh TV counter card open its matching collection.
- [x] Verify counter values, navigation links, desktop/phone layout (320px and 360px), and the full test suite (590 passed, 4 skipped).
- [x] Archive eight invalid imported asset pointers; verify all 620 deployable media pointers without local downloads.
- [x] Preserve external station artwork in both publishing checks and update the protected GitHub files.
- [ ] Verify the complete Pages export under GitHub-style settings; Lovable preview-only prerender settings disable redirects.

# Repository import

- [x] Import all repository routes, styles, bundled content, and existing external sources.
- [x] Transfer all eight project-specific asset pointers and verify their bytes.
- [x] Resolve preview catalog compatibility and confirm build OK.
- [x] Run existing tests: 93 files passed, 549 tests passed, 4 skipped.
- [x] Exercise desktop and phone entrance, class navigation, search, radio, TV guide, sitemap, and transferred images.
- [ ] Verify TMDB metadata (awaits the original TMDB_API_KEY in Secrets).
- [x] Confirm third-party audio/video playback: a movie played end to end (58 min), live TV "Watch live" started a stream, live stations now play, and song pages load.
- [ ] Update canonical address and external callers (awaits publishing and the chosen final address).

# Browsing experience

- [x] Show loading feedback during infinite scrolling.
- [x] Put Ugandan TV stations first, with translated movies below.
- [x] Stabilize section themes and honour explicit toggles.
- [x] Add a distinct movie download control for the selected release.
- [x] Check desktop and phone browsing and focused tests.

# Live radio stations (found while verifying playback)

- [x] Tapping a live station (Galaxy FM, Baba FM, Radio Pacis, Crooze FM) opens "Music couldn't be loaded" instead of the station. All 236 station links on the radio home are affected.
- [x] A missing catalog file must show the clean "Not in the collection" page, not a server error: the preview answers `accept: application/json` requests for absent files with 406, which `readCatalog` treats as a generic failure.
- [x] Movies play end to end; live TV "Watch live" starts a stream; ordinary song pages return 200.

# Low-data performance

- [ ] Keep full international catalogs out of startup; retain directories, search and station links.
- [ ] Defer Radio's lower shelves and artwork until needed.
- [ ] Default live TV to low-data quality and smaller buffers; offer a quality choice.
- [ ] Remove Radio's unnecessary icon-font requests while preserving Library icons.
- [ ] Verify focused tests, phone browsing and playback.
