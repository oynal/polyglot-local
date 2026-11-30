# Polyglot Local V10

![Version](https://img.shields.io/badge/version-0.10.0-blue) ![License](https://img.shields.io/badge/license-MIT-green)

A local-first Chrome extension for translating web pages, YouTube / Netflix native subtitles, selected text, and image regions using **ChatGPT GPT only**. The extension uses the official Sign in with ChatGPT OAuth flow and a local Node.js companion service.

**Development preview / 開發預覽版** · [繁體中文](README.zh-TW.md) · [V10 specification](docs/V10_SPEC.md) · [Codex handoff](CODEX_V10_HANDOFF.md)

## V10 highlights

- **GPT-only runtime:** no Google Free, Google Cloud, Chrome on-device Translator, Gemini, Claude, external API key, or automatic provider fallback.
- **Three independent model profiles:** Web translation, Video subtitle translation, and Image / comic translation each have their own model selection.
- **Three independent reasoning controls:** each profile has its own `reasoning.effort` selection. Supported options are shown per model: None, Minimal, Low, Medium, High, and X-High. Unsupported options are hidden; “Model default” omits the parameter.
- **Actual API wiring:** the selected reasoning effort is sent to the OpenAI Responses API request body. It is not merely a UI preference.
- **V9 subtitle foundation retained:** YouTube and Netflix native subtitle capture paths, manual DevTools capture, timestamped cue parsing, rolling 120-second progressive pretranslation, live fallback, playback-aware scheduling, diagnostics, and native subtitle rendering.
- Web page original / translated-only / bilingual modes, smart article / full-page scope, viewport-first translation, formatting-marker preservation, selection translation, image-region OCR / translation, multi-account OAuth, queue prioritization, cancellation, and persistent local cache.

## Installation

1. Extract the complete project. Install [Node.js 22 or newer](https://nodejs.org/). No `npm install` is required; runtime uses Node built-ins.
2. From the project root, run `node server/server.mjs`. Keep the terminal open. The service binds only to `127.0.0.1:18765` and prints a local pairing code. Do not share the code.
3. Open `chrome://extensions/`, enable Developer mode, choose **Load unpacked**, and select the `extension/` directory.
4. Open the extension options, paste the local pairing code, and save it.
5. Choose **Continue with ChatGPT**. Confirm that the sign-in page is on the official `auth.openai.com` domain and complete authorization. Return to the options page and refresh the connection status.
6. Click **Get / refresh available models**. Select a model and reasoning effort separately for Web, Subtitle, and Image. For image translation, choose a model that supports image input.
7. Reload YouTube / Netflix after loading the extension, enable the platform's native captions, and select bilingual or translated-only mode. Use subtitle diagnostics to inspect track acquisition and the number of translated cues ready ahead.

## Model and reasoning settings

| Workload | Independent settings |
| --- | --- |
| Web pages and selected text | Model + reasoning effort |
| YouTube / Netflix subtitles | Model + reasoning effort |
| Selected image / comic region | Model + reasoning effort |

Reasoning effort is sent as `reasoning: { effort: "..." }` in the Responses API request. Model support differs. The catalogue's explicit capability metadata takes precedence; the application has conservative fallbacks for documented GPT families. Unknown models expose only the provider default instead of guessing. If a model does not support an effort, it is not offered in the selector.

The six UI options are not guaranteed to appear for every model. For example, documented GPT-5.5 / GPT-5.6 / GPT-5.4 models do not expose `minimal`; GPT-6.2 Astra / Sol also reject `none` and do not expose `minimal`. The current API also defines `max`, but V10 intentionally does not expose it because it is outside the agreed V10 control set.

## Subtitle behaviour and compatibility

V10 preserves the V9 subtitle acquisition and rendering implementation. The rolling 120-second lookahead is a scheduling target, not a guarantee that the entire future window is always filled. If a readable native subtitle track cannot be acquired, the optional live fallback can translate visible captions with additional delay. No DRM circumvention, video/audio extraction, cookie collection, or playback-manifest rewriting is implemented.

The project owner reported successful YouTube and Netflix use with V9. That report is not a guarantee for every video, language, region, account, or future platform change. Disney+, Prime Video, Apple TV+, and Max do not have dedicated adapters in this release.

Historical V9 mock metrics are retained in `docs/v0.9.0-test-results.txt`; they are not V10 results and are not real-site latency benchmarks. V10 local integration and live-site verification are intentionally left for the user's Codex workflow. See `V10_TEST_PLAN.txt`.

## Usage, privacy, and limitations

- Each user authorizes their own ChatGPT account. ChatGPT plan usage is limited and may depend on plan, model, workspace, and account usage settings. If the account allows additional credits, requests may consume them. The application does not buy credits, use API keys, or switch providers automatically. Review ChatGPT Settings → Usage.
- Higher reasoning effort can increase reasoning-token usage and latency. The effect depends on model, task, and account allowance.
- Web text, selected text, subtitles, context, and selected image regions are sent to OpenAI only when the corresponding translation action is invoked. OpenAI service terms and data controls apply.
- OAuth tokens are stored locally in `~/.polyglot-local/state.json`. Translation cache is stored locally in `~/.polyglot-local/translations-v4.json`. A legacy V9 `translations-v3.json` cache is not reused and is deleted when the user explicitly clears the cache. These files are not application-encrypted. The cache can contain translated content; clear it from the options page.
- The service is loopback-only and requires a local pairing code. Do not expose it to a public network or share the pairing code / state file.
- Image translation requires a vision-capable model. Manga text erasure and typesetting are not implemented.

See [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md), and [V10 specification](docs/V10_SPEC.md).

## Development and verification

```bash
node --test tests/*.test.mjs
for f in extension/*.js server/*.mjs tests/*.mjs; do node --check "$f" || exit 1; done
```

The loopback integration test uses port `18765`; stop any running Polyglot Local service before running the test suite. Browser mock tests require Python, Playwright, and Chromium. See [CONTRIBUTING.md](CONTRIBUTING.md) and `V10_TEST_PLAN.txt`. The included `test-results.txt` is a handoff status, not a claim that V10 was deployed or tested against live ChatGPT / YouTube / Netflix in this environment.

## License and affiliation

MIT. Independent project; not affiliated with OpenAI, ChatGPT, Google, YouTube, Netflix, Disney, or Immersive Translate. All service usage remains subject to the applicable provider terms.
