# Polyglot Local V10.1

![Version](https://img.shields.io/badge/version-0.10.1-blue) ![License](https://img.shields.io/badge/license-MIT-green)

A local-first Chrome extension for bilingual web pages and YouTube / Netflix native subtitles, with three selectable engines for text translation: ChatGPT GPT, Google Free, and Chrome's on-device Translator API. Image / comic OCR remains GPT-powered.

**Development preview / 開發預覽版** · [繁體中文](README.md) · [V10.1 specification](docs/V10_SPEC.md)

## V10.1 highlights

- **Independent page and subtitle providers:** choose ChatGPT GPT, Google Free, or Chrome Local separately for web-page and video-subtitle translation.
- **GPT-only image OCR:** selected image / comic regions still use a vision-capable GPT model; free text engines do not pretend to provide OCR.
- **Three independent GPT model profiles:** Web, Subtitle, and Image retain separate model selections and separate `reasoning.effort` settings.
- **Google Free:** no API key or ChatGPT subscription is needed. It uses Google's public web translation endpoint, not the official paid Google Cloud Translation API. It may be rate-limited or changed without notice; text is sent to Google over HTTPS.
- **Chrome Local:** uses the browser's built-in Translator API. A language model is downloaded on first use; after it is ready, translation runs on-device. Chrome 138+ desktop is the documented baseline; language-pair availability varies.
- **No automatic paid fallback:** Google Free errors do not silently switch to GPT or consume ChatGPT usage.
- **V9 subtitle foundation retained:** YouTube / Netflix native subtitle capture, manual DevTools capture, timestamped cue parsing, rolling 120-second progressive pretranslation, live fallback, playback-aware scheduling, diagnostics, and native subtitle rendering.

## Provider matrix

| Workload | GPT | Google Free | Chrome Local |
| --- | --- | --- | --- |
| Web pages / selected text | Yes | Yes | Yes |
| YouTube / Netflix subtitles | Yes | Yes | Yes |
| Image / comic OCR | Yes | No | No |
| ChatGPT login required | Yes | No | No |
| Translation text leaves device | To OpenAI | To Google | No, after model download |

## Installation

1. Download the portable ZIP for your system from the [download page](https://oynal.github.io/polyglot-local/) and extract it. The portable ZIP includes Node.js. If you clone this repository instead, install Node.js 22 or newer.
2. If using GPT or Google Free, double-click the platform launcher in the portable ZIP, or run `node server/server.mjs` from a source checkout. Keep the terminal open. The companion service binds only to `127.0.0.1:18765` and prints a local pairing code.
3. Open `chrome://extensions/`, enable Developer mode, choose **Load unpacked**, and select the `extension/` directory.
4. If using GPT or Google Free, open extension options and save the local pairing code.
5. If using GPT, choose **Continue with ChatGPT**. Confirm the sign-in page is on the official `auth.openai.com` domain and complete authorization.
6. Open the extension popup and select a provider independently for Web and Video subtitles.
7. For Chrome Local, select the source language and click **Prepare Chrome Local Translator**. The first use may download a language model. After preparation, page and subtitle translation can work without the companion service or ChatGPT login.
8. For GPT, refresh the available model list and configure independent model / reasoning settings for Web, Subtitle, and Image. The image model must support image input.
9. Reload YouTube / Netflix after loading the extension, enable native captions, and select bilingual or translated-only mode.

## GPT model and reasoning settings

| Workload | Independent model | Independent reasoning effort |
| --- | --- | --- |
| Web pages and selected text | Yes | Yes |
| Video subtitles | Yes | Yes |
| Image / comic OCR | Yes | Yes |

Reasoning effort is sent as `reasoning: { effort: "..." }` in the Responses API request. Model support differs. Explicit catalogue capability metadata takes precedence; conservative documented model-family fallbacks are used where available. Unknown models expose Model default only. Unsupported values are hidden. Higher effort can increase token usage and latency. ChatGPT plan usage is limited and depends on account / model allowances.

## Free engine limitations

### Google Free

- Uses `https://translate.googleapis.com/translate_a/single`, an unauthenticated public web endpoint. This is not the supported Google Cloud Translation API and has no Cloud API SLA.
- No API key or ChatGPT subscription is required. The endpoint may rate-limit, block, or change without notice.
- Text is sent to Google over HTTPS. Do not use for confidential or regulated content.
- HTTP errors and rate limits are surfaced to the user. There is no automatic GPT / paid fallback.
- The local Node.js companion service is required to call this endpoint from the extension.

### Chrome Local

- Uses the built-in `Translator` API. The documented baseline is Chrome 138+ on desktop; Chrome mobile is not supported by this API. Other browsers are not guaranteed.
- Available language pairs depend on Chrome's downloaded model support. First use may download a model.
- Once downloaded, translation runs on-device; translation text is not sent to Google or OpenAI.
- Each tab needs to prepare the local translator. Changing the source or target language requires preparing it again.
- It is a task-specific translation model, not a GPT reasoning model, and it does not provide image OCR.

## Subtitle behaviour and compatibility

V10.1 preserves the V9 subtitle acquisition and rendering implementation. The rolling 120-second lookahead is a scheduling target, not a guarantee that the entire future window is always filled. If a readable native subtitle track cannot be acquired, the optional live fallback can translate visible captions with additional delay. No DRM circumvention, video/audio extraction, cookie collection, or playback-manifest rewriting is implemented.

The project owner reported successful YouTube and Netflix use with V9. That report is not a guarantee for every video, language, region, account, or future platform change. Disney+, Prime Video, Apple TV+, and Max do not have dedicated adapters in this release.

## Usage, privacy, and limitations

- GPT requests use the user's own eligible ChatGPT authorization. The application does not use API keys, buy credits, or silently change providers.
- Google Free sends only the requested text to Google's public endpoint when explicitly selected. It may be rate-limited.
- Chrome Local performs translation on-device after its model is downloaded.
- OAuth tokens are stored locally in `~/.polyglot-local/state.json`. The persistent translation cache is stored in `~/.polyglot-local/translations-v4.json`. These files are not application-encrypted. Cache entries can contain translated text; clear them from the options page.
- The service is loopback-only and requires a local pairing code for GPT and Google Free. Do not expose it to a public network or share the pairing code / state file.
- Image translation requires a vision-capable GPT model. Manga text erasure and typesetting are not implemented.

See [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md), and [V10.1 specification](docs/V10_SPEC.md).

## Development and verification

```bash
node --test tests/*.test.mjs
for f in extension/*.js server/*.mjs tests/*.mjs; do node --check "$f" || exit 1; done
python tests/local_mock.py
python tests/browser_mock.py
```

The loopback integration test uses port `18765`; stop any already-running Polyglot Local service before running the test suite. Browser mocks require Python, Playwright, and Chromium. `test-results.txt` records the checks actually run in the authoring environment; live ChatGPT / Google / YouTube / Netflix verification must be recorded separately by the user / Codex.

## License and affiliation

MIT. Independent project; not affiliated with OpenAI, ChatGPT, Google, YouTube, Netflix, Disney, or Immersive Translate. All service usage remains subject to the applicable provider terms.
