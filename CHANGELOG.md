# Changelog

All notable changes to this collection. Format based on Keep a Changelog; versions follow SemVer.

## [0.9.0] — 2026-12-01 — FX complete, samples pending approval

### Added
- **Lucid Dreams** pack: `config.json` with four FX (Pillow Talk, Lucid Echo, Weightless, Sleep Paralysis).
- **The Dream Is Watching** pack: `config.json` with four FX (Memory Bloom, Mirror Voice, Melting Hours, Wakeless).
- Every FX has a handle mapping, a shake mapping and an LFO.
- `tools/validate.py`: checks configs (including stacked handle + shake + LFO ranges and a 0.85 feedback ceiling) and any samples against the EP-2350 spec.
- `tools/install_samples.py`: installs approved WAVs and adds the `samples` block.
- `tools/export_fx.py`: per-FX reference JSON.
- Documentation: installation, technical specifications (with hardware limitations and compromises), performance guide, sample inventory.

### Sample changes
- None yet. All eight slots are proposals awaiting Nola Drift's files and approval. Until then each pack uses the EP-2350's internal sounds.
