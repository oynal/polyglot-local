# Changelog

## 0.10.0 — 2026-12-01

- Rebase on the complete v0.9.0 project while preserving YouTube / Netflix subtitle acquisition, progressive 120-second lookahead, native caption rendering, selection translation, image-region translation, OAuth profiles, queueing, and persistent cache.
- Make ChatGPT GPT the only translation engine. Remove Google Free, Google Cloud, Chrome on-device translation, and their configuration / runtime paths.
- Split model selection into independent Web, Subtitle, and Image profiles.
- Split reasoning-effort selection into independent Web, Subtitle, and Image profiles.
- Send the selected `reasoning.effort` in the Responses API request; omit it only when the user selects model default.
- Populate reasoning choices from model-catalogue capability metadata where available, with conservative documented model-family fallbacks.
- Version the translation cache to V4 and include reasoning effort and context in cache keys to prevent cross-setting reuse.
- Add V10 regression tests and Codex handoff / verification instructions.

## 0.9.0 — 2026-11-30 (historical)

- YouTube subtitle response capture, SRV3, transcript fallback, empty response diagnostics.
- Netflix caption metadata handling and manual DevTools response capture.
- Retained 120-second progressive lookahead, cached native subtitle rendering, and optional floating toolbar.

Earlier versions: [development history](docs/development-history.zh-TW.md).
