# Source

Based on `charles-store-screenshots` from [LemonFace0309/charles-skills](https://github.com/LemonFace0309/charles-skills/tree/4fc00ba7b56b7856d602067c1e876aa2389f9561/skills/design/charles-store-screenshots)
at commit `4fc00ba7`, under its MIT license (`LICENSE`).

Changes from upstream:

- Renamed to `app-store-screenshots`.
- `scripts/shots.py` reads the browser path from `SHOTS_CHROME` when set, so `render` works where Google Chrome is not at its macOS path.
- Added `scripts/mockup.py` (store search and product-page mockup), `scripts/asc_upload.py` (App Store Connect API upload with backup and dry run), `assets/cut.css` and `references/store.md`.
- Headline copy is handed to the `copywriting` and `copy-editing` skills; the upstream copy patterns were replaced by the screenshot limits.
- Steps 9 (store mockup) and 10 (upload) and notes on variations added to `SKILL.md`.
- The upstream `README.md` and `examples/` images are left out.

`art` and `cutout` call paid APIs (OpenAI, fal.ai) and need `OPENAI_API_KEY` and `FAL_KEY`. `render`, `font`, `board` and `mockup` run locally.
