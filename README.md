# ProgrammingVerse YouTube Growth Workspace

This repository contains the audit, publishing strategy, metadata plan, and reusable brand assets for [ProgrammingVerse](https://www.youtube.com/@ProgrammingVerseDev).

## Key files

- [YOUTUBE_CHANNEL_AUDIT_AND_STRATEGY.md](YOUTUBE_CHANNEL_AUDIT_AND_STRATEGY.md) — public-channel audit, keyword opportunities, competitor benchmark, prioritized growth plan, and measurement system.
- [VIDEO_METADATA_PLAN.md](VIDEO_METADATA_PLAN.md) — exact channel copy, title replacements for the 13-part system-design series, descriptions, playlist renames, and publishing templates.
- `assets/channel/` — banner, profile image, watermark, and thumbnail artwork.
- `scripts/create_channel_branding.py` — deterministic generator for the current branding assets.

## Regenerate branding assets

```bash
python3 scripts/create_channel_branding.py
```

The script expects `assets/channel/programmingverse-banner-background.png` and writes the final banner, profile picture, watermark, and 26 English/Hindi thumbnails for Chapters 1–13.

## Live-channel safety

The target public channel ID is `UCUTJMke-IvQ8e3LUPQNqgxQ`. Do not apply this plan to the empty `Sachin Kumar` Studio channel (`UCLHctrtwFZqYqamreLaz0QQ`).
