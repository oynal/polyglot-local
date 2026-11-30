# Changelog

## 0.10.1 — 2026-12-01

- Restore selectable Google Free and Chrome on-device Translator API for Web and Video Subtitle translation.
- Keep ChatGPT GPT as the default provider and preserve the independent Web / Subtitle / Image GPT model and reasoning-effort settings from V10.0.
- Add independent `pageEngine` and `subtitleEngine` preferences; V10.0 users without these keys continue to default to GPT.
- Add Google Free server routing using the unauthenticated public web endpoint, bounded text chunking, subtitle cue marker batching, provider-specific persistent cache keys, and visible rate-limit errors.
- Google Free does not require ChatGPT OAuth and never silently falls back to GPT or a paid provider.
- Restore Chrome's built-in Translator API for on-device page and subtitle translation, with language-pair preparation, download progress, bounded per-tab memoization, cancellation, and explicit unsupported-pair errors.
- Keep image / comic OCR GPT-only.
- Update popup provider selectors, privacy disclosures, README, technical specification, Codex handoff, and tests.
- Add Google Free unit / loopback tests and restore the Chrome Local browser mock.

## 0.10.0 — 2026-12-01

- Rebase on the complete v0.9.0 project while preserving YouTube / Netflix subtitle acquisition, progressive 120-second lookahead, native caption rendering, selection translation, image-region translation, OAuth profiles, queueing, and persistent cache.
- Make ChatGPT GPT the only translation engine.
- Split model selection into independent Web, Subtitle, and Image profiles.
- Split reasoning-effort selection into independent Web, Subtitle, and Image profiles.
- Send the selected `reasoning.effort` in the Responses API request; omit it only when the user selects model default.
- Populate reasoning choices from model-catalogue capability metadata where available, with conservative documented model-family fallbacks.
- Version the translation cache to V4 and include reasoning effort and context in cache keys to prevent cross-setting reuse.

## 0.9.0 — 2026-11-30 (historical)

- YouTube subtitle response capture, SRV3, transcript fallback, empty response diagnostics.
- Netflix caption metadata handling and manual DevTools response capture.
- Retained 120-second progressive lookahead, cached native subtitle rendering, and optional floating toolbar.

Earlier versions: [development history](docs/development-history.zh-TW.md).
