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
