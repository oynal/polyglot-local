# Polyglot Local

![Version](https://img.shields.io/badge/version-0.9.0-blue) ![License](https://img.shields.io/badge/license-MIT-green)

A local-first, ChatGPT-powered Chrome translation extension for bilingual websites, video subtitles and selected images. Each user connects their own ChatGPT account. No centralized translation server is required.

**Development preview / 開發預覽版** · [繁體中文](README.zh-TW.md) · [Development history](docs/development-history.zh-TW.md)

## Features

- Bilingual, translated-only and original web page modes; smart article or full-page scope; viewport-first progressive rendering.
- YouTube and Netflix native subtitle integration, timestamped subtitle acquisition, a rolling 120-second translation lookahead, optional live fallback, and playback-aware scheduling.
- ChatGPT translation via official Sign in with ChatGPT, with separate model choices for web pages and subtitles.
- Selected text and GPT-powered image-region translation. Image translation can use paid allowance; automatic manga typesetting is not included.
- Persistent server-side translation cache (up to 12,000 entries), optional floating toolbar, and subtitle diagnostics.

## Installation

1. Download this repository (Code → Download ZIP) and extract it. Install [Node.js 22+](https://nodejs.org/).
2. In the project root run `node server/server.mjs`. Keep the terminal open and copy the displayed pairing code privately.
3. Visit `chrome://extensions/`, enable Developer mode, click Load unpacked, and select the `extension/` directory.
4. Open the extension options, enter the pairing code and save.
5. Choose Continue with ChatGPT, sign in on the official OpenAI domain, grant eligible plan usage, refresh status and choose a model. Each user uses their own account and allowance.
6. For video subtitles, reload the video page, enable native captions and choose bilingual or translated-only mode. Check subtitle diagnostics for acquired cues and ready-ahead count. See [detailed troubleshooting](docs/development-history.zh-TW.md).

## Compatibility and performance

The project owner reports successful use on YouTube and Netflix with v0.9.0. This is not an independent compatibility certification; platform changes, languages, regional variants and video types can affect acquisition. Disney+, Prime Video, Apple TV+ and Max do not yet have dedicated adapters. No DRM circumvention is implemented.

The historical mock test measured 80 cached YouTube-style DOM cue updates: p95 0.60 ms, maximum 0.70 ms, zero translation requests for those cached cues. This is **not** network latency, cue-to-screen timing or a real platform benchmark. The 120-second lookahead is a scheduling target, not a guaranteed filled buffer. Unavailable future cues use optional live fallback and may be delayed.

## Cost and privacy

Eligible ChatGPT plan usage is limited, may consume credits if permitted by the account, and is not unlimited. Do not rotate accounts to bypass usage limits. See [Privacy](PRIVACY.md) and [Security](SECURITY.md).

## Development

Runtime uses Node built-ins without npm dependencies. Run `node --test tests/*.test.mjs` from the root. Browser mocks require Python, Playwright and Chromium; see [test instructions](CONTRIBUTING.md). [Historical test results](test-results.txt) distinguish mocked and live behavior.

## Roadmap

Disney+ and other platform adapters, reproducible live compatibility testing, subtitle style controls, easier local setup, OCR and document translation. No release dates promised.

## License and affiliation

MIT. Independent project; not affiliated with OpenAI, YouTube, Netflix, Disney or Immersive Translate. Service usage remains subject to the applicable provider terms. See [LICENSE](LICENSE) and [references](docs/development-history.zh-TW.md).
