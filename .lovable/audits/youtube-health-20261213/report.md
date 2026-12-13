# Google Drive and YouTube audit

Checked 13 December 2026 (UTC).

## YouTube

All 510 Beta YouTube lesson URLs were checked using YouTube oEmbed.

- 462 responded successfully. This is endpoint availability, not a full playback guarantee.
- 47 returned HTTP 403 on all three attempts. This does not establish whether embedding is disabled, the video is private, or another access restriction applies.
- 1 returned HTTP 400 on all three attempts and needs URL/provider review.
- 0 returned repeated HTTP 404/410.
- 0 records were pruned. All uncertain links were preserved, not marked as validated.

The safe-pruning dry run checked the complete 60,277-record catalog and confirmed zero eligible removals. No category counts, menus, or Fresh TV snapshots needed regeneration because the catalog was unchanged.

## Google Drive

The catalog includes 4,484 Google links: 4,300 Drive shares, 116 Google Docs links, and 68 Google usercontent links. They were not audited because the Google Drive connection was declined. They remain untouched and are not classified as working or missing.

An authenticated Drive result is not proof of anonymous visitor access; permission failures must remain separate from confirmed deletion.

## Repeating the YouTube audit

`python scripts/check-documents-health.py --host youtube.com --host youtu.be --output /tmp/beta-youtube-health --max-seconds 1500`

`python scripts/prune-documents-health.py --results /tmp/beta-youtube-health/results.json --expected 0`

Use a fresh output directory for a fresh scan, or `--retry-review` to retry uncertain results. The expected count must match the actual reviewed missing count before applying any future pruning.
