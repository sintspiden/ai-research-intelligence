# Local AI research intelligence

Initial baseline: 2026-12-05 (Asia/Tokyo). Purpose: improve practical local AI capability without sacrificing model quality, context, or stability. This is a decision log, not a news feed.

- [Hardware and PCIe constraints](hardware.md)
- [Inference performance frontier](landscape/performance-frontier.md), [models](landscape/models.md), and [inference engines](landscape/inference-engines.md)
- [Local generative AI workflows](landscape/generative-ai.md)
- [Qwen4 on one R9700: evidence and first-pass memory budget](investigations/qwen4-r9700.md)
- [Mechanically verified software-factory baseline](research/agentic-engineering/verification-baseline.md)
- [Watchlist and promotion criteria](watchlists/active.md)
- [Briefing formats and editorial rules](briefings/README.md)
- [Machine-readable benchmark evidence](evidence/inference-2026-12-05.json)

## The first decision

Keep Qwen3.8-Flash-Next as the operational reference. Compare Qwen4-35B-A3B UD-IQ4_XS on upstream llama.cpp Vulkan at matched reasoning, fidelity, vision, and context. The 95.62 tok/s short-context measurement is encouraging, but there is not yet a comparable 256k Q8 result here. Keep hrx-loom as a separate speed investigation, not an automatic replacement.

## One-way publication

The private GitHub repository is for cloud-produced research only. The workstation consumes published documents; nothing from the workstation returns, including through GitHub. No local access, return channels, Actions, telemetry, executable automation, or credentials. Do not ingest workstation-origin repository content. All proposed experiments are for independent review. Keep historical briefings immutable except for explicit correction notes; update living references in place with dates.

## Browse locally

From the repository root, run the following with Python 3.8 or newer.

```sh
python3 viewer/build.py
```

Open `_site/index.html` directly in your browser. Rebuild after pulling updates. The latest dated daily briefing opens first. Use the date archive, topic selector or full-text search to browse. Citations open only when clicked. All generated content stays in the ignored output directory.

Place Markdown in the repository root or under briefings, investigations, landscape, research or watchlists. Evidence accepts Markdown and JSON. Use YYYY-MM-DD in briefing filenames for date sorting. The reader supports headings, paragraphs, lists, tables, bold, inline code, fenced code and Markdown links. Relative research links and heading fragments are checked at build time. Images are rendered as labels and HTML as text.

## Opt in to staged build checks

```sh
git config --local core.hooksPath .githooks
```

A normal git commit runs the executable pre-commit hook. It materializes the index tree into a temporary directory and runs that snapshot's builder. The working copy and generated site cannot supply missing staged inputs.

## Hosted publication through the GitHub integration

1. Read repository metadata, main ref and the recursive tree. Require the owner-approved public visibility, the expected previous publication SHA, an untruncated tree, verified path/mode/blob identities, and only the approved .github/workflows/pages.yml workflow. Stop on drift or unknown sources.
2. In an isolated managed checkout reconstruct the approved base from verified output bytes. Compare the complete `git ls-tree -r HEAD` manifest against the remote tree. Configure the hook above and confirm `git config --get core.hooksPath` reports .githooks. Verify the hook comes from the approved tree, is executable and has mode 100755.
3. Stage the intended edits and run a real `git commit` with hooks enabled. Stop on failure. Use `git ls-tree -rz HEAD` as the validated manifest. For each changed regular file, take the exact bytes from `git cat-file blob <blob-sha>`. Create GitHub blobs and require each returned SHA to match. Submit changed entries with their committed paths, modes and SHAs to create_tree atop the verified base tree. Represent intended deletions explicitly. Require the returned recursive path/type/mode/SHA manifest to match the local tree, including preserved entries, before advancing main.
4. Create a remote commit using that tree and exactly the previously verified main SHA as its sole parent. Recheck visibility and main, then update_ref with force=false and expected_sha equal to the verified parent. Stop on drift. Verify the published main SHA and complete recursive manifest again. API writes bypass local hooks; the successful hosted staging commit and matching tree provide the build check.

## Public GitHub Pages reader

Pushes to main and manual dispatch build the public edition with `python3 viewer/build.py --public`. The workflow uploads only `_pages/index.html`. The offline edition includes the complete research collection. The public edition includes only paths and SHA-256 digests reviewed in `viewer/public-sources.json`. Repository files themselves follow the repository's public visibility.

For each public update, review the complete outgoing document and citations for public release, verify its assistant-authored provenance, then record its exact path and `sha256sum` in the manifest. Include any linked research in the same review. Run both builds, commit with the hook and follow the validated publishing procedure above. Verify the Pages workflow and live document links after publication. In Settings → Pages, the build source is GitHub Actions.
