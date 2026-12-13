# Google access-barrier exclusions — 13 December 2026

Excluded 82 restricted Google links by explicit user approval; these are access barriers, not confirmed deleted files. The Beta catalog now contains 60,195 entries across 70 categories. All 510 YouTube entries and four uncertain Google timeouts remain.

- `removed-records.json` preserves complete original items, category, original position, and audit evidence for restoration.
- `audit-results.json.gz` preserves the complete pre-pruning catalog snapshot and statuses; its uncompressed checksum is in `audit-snapshot.sha256`.
- `prune-summary.json` records the applied operation, including the 16 affected categories.
- `audit-summary.json` and `audit-report.md` describe the pre-pruning audit, not current catalog counts.

To restore, insert each archived item into its named category near its original position (checking the URL is not already present), recalculate category counts, and run `bun scripts/build-beta-site-menu.ts`. Do not rerun pruning with this old snapshot against a modified catalog.
