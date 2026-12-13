<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.

## What Lovable manages

Rules outside this block are the project's own. Change the pieces below in
Lovable, not by hand. With the [Lovable MCP](https://mcp.lovable.dev)
connected, `send_message` asks Lovable to do it; otherwise ask the user to
use the editor.

- **Database.** Do not add or edit `supabase/migrations/` or `drizzle/`.
  Ask Lovable to change the schema.
- **Generated files.** Do not edit a file whose header says it is automatically
  generated.
- **AI gateway.** Keep model calls on Lovable's gateway, and keep
  `LOVABLE_API_KEY` out of browser code.
- **Connectors.** Lovable provides native connectors. `list_connectors` shows
  which are enabled; `get_connector_setup_url` only returns the dashboard link. When a
  connector is enabled, calls go through the connector gateway and need
  `LOVABLE_API_KEY`. When Lovable does not provide one, users can bring their
  own key and store it in Secrets.
- **Secrets.** Lovable manages them. Do not put secret values in the repo.
<!-- LOVABLE:END -->


## Imported application
- Beta link audits use the read-only, resumable offline health checker; require repeated 404/410 for missing reports and keep access/transient failures separate to avoid unsafe pruning.
- Targeted audits use repeatable exact-host filters but retain the complete catalog snapshot in reports, so pruning cannot affect unaudited providers.
- Public Google audits need no account connection; inspect bounded GET bodies and sign-in redirects, classify repeated Google 404/410 as unavailable rather than confirmed missing, because private files can be hidden behind 404.
- Google access-barrier exclusions require explicit opt-in, an exact expected count, the full matching audit snapshot, and archived removed records; keep review/unavailable and non-Google restrictions so uncertainty never becomes deletion evidence.
- Explicit YouTube review exclusions use scripts/exclude-reviewed-youtube.py with a full matching snapshot, exact count and restoration archive; the educational snapshot builder respects src/data/freshflix/youtube-exclusions.json across all sources to prevent reintroduction. These exclusions are not confirmed deletion evidence.
- Preserve the repository application's routes, shared library/Fresh TV/radio shell, styles, and public catalogs; the user requested the app, not GitHub's page.
- Keep target TanStack and platform configuration versions unchanged when merging source dependencies, to retain hosting compatibility.
- Import immutable international station snapshots through real, size-bounded JSON modules instead of custom virtual Vite modules, because the preview SSR resolver does not support those virtual modules.
- Keep existing external media providers and public catalog endpoints; record unavailable provider credentials and publishing cutover separately from code import.

- Live TV and radio groupings (genre, continent) live in src/lib/live/continents.ts plus the cached shelf builders in live-tv.ts and live-stations.ts, so home shelves and filters share one definition.
- Selecting a TV channel pushes a history entry while filter typing replaces it, so Back behaves like a normal page change.

- Section theme resolution lives in src/lib/theme.ts; share defaults across bootstrap and navigation, and ignore effects from outgoing sections retained by router suspense so they cannot overwrite the incoming theme.
- Catalog append loading uses the shared FeedLoading status; keep it visible at the append point while requests are pending so scrolling does not appear stalled.
- Movie download links use the currently selected catalog release and the original provider; never buffer whole movies in the browser or add an unrestricted media proxy.
- Live stations resolve as the `live-radio` artist built in src/lib/music/live-radio-artist.ts, and catalog reads treat any 4xx as a missing record, so station pages never depend on an on-disk artist file.
- Search pages include live stations and TV channels via searchStations/searchLiveTvChannels, ranked by src/lib/live/rank.ts, so search and the live directories share one match rule.
- Homepage number cards use the shared PlatformStats component with visibility-triggered, reduced-motion-aware animation; TV totals use compact catalog summaries rather than downloading full catalogs.
- Radio station artwork uses public catalog URLs; archive invalid foreign-project pointers outside src/public in .lovable/imported-asset-pointers so publishing never downloads them or deletes another project's assets. International catalogs use the bundled snapshot modules, not the archived pointers.
- Standalone media rewriting leaves absolute third-party asset URLs unchanged when no project pointer owns their path; provider sites can use the same URL shape.
- Verify GitHub Pages exports in an isolated copy without DEV_SERVER__PROJECT_PATH or LOVABLE_SANDBOX; preview-only prerender settings disable redirects and are not representative of GitHub Actions.
- Keep Radio entry pages and stats destinations in githubPagesPaths, including the sitemap-listed live directory; Pages has no SSR fallback for missing exported pages.
- New Documents (Beta) lives in src/data/new-documents (one JSON per category) and /new-documents/$category, reusing the shared listing; keep non-video resources separate; approved YouTube lessons appear in Fresh TV.
- Readers and whole-file downloads of CORS-blocked public library documents use /api/public/test-document via testDocumentPreviewUrl; restrict hosts, paths and file formats so it never becomes an open proxy. Resolve PDF reader URLs against the parent page before loading PDF.js, because srcDoc has an about:srcdoc location.
- Recognise Google file links through the shared google-documents parser for listings, previews and downloads; use provider iframe previews and browser download/export links rather than fetching Google interstitials or bypassing access permissions.
- Use the shared document MIME map and final URL/Content-Disposition for streamed files and download blobs; allowlisted library non-PDF files use download/open controls instead of unreliable external embeds.
- Validate every library redirect with the same host/path allowlist; resolve extensionless Sharebility links through HEAD metadata, so PDF readers and filenames use the actual file without opening a general proxy.
- Beta listings include validated YouTube lessons and Sharebility download-manager links; Google usercontent uses provider access controls rather than proxy fetching.

- Educational videos use a deduplicated validated snapshot generated from Beta resources and the frozen Glorious catalog, dedicated Fresh TV collection/detail routes, and shared LandscapeCard/MoviePlayer components, so documents and movie IDs remain unchanged. Keep curriculum assignments as level/class/subject/topic tuples per video and match filters against one tuple to prevent false combinations across duplicate source entries; collection filters live in URL search and reset downstream selections.
- Beta site grouping: src/lib/beta-sites.ts is the one host-to-site map; site pages use `/new-documents/<site>--<category>` keys filtered in new-documents.ts, and the Beta menu branch is regenerated with `bun scripts/build-beta-site-menu.ts` after Beta data changes, so menu, pages and counts never drift.
- Fixed scraped Beta libraries use scripts/import-beta-libraries.py with source-assigned classes, per-category URL deduplication and separate unlinked-record reports; this preserves existing entries and course metadata without guessing classes or introducing dead controls.
- TutorView query filenames are recognised only on its public r2_file endpoint; new library proxy targets use exact hosts and bounded public download paths to avoid unrestricted fetching.
- Recover TutorView metadata offline with scripts/recover-tutorview-links.py using the first JSON payload, matching record IDs and public r2_file URLs; keep failed recovery separate, because trailing thumbnail errors are not evidence of deletion.
- Teacher.ac harvests use scripts/harvest-teacher-ac.py with per-hop redirect validation and bounded page reads; import reviewed snapshots via scripts/import-beta-libraries.py --teacher-ac, preserving source classes and per-category deduplication so mixed sets are not guessed from filenames.
- Beta category JSON loads through Vite URL assets with no-inline, never JSON module imports, to keep catalog bytes out of the server package; the category index remains a small imported manifest.
