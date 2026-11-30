# Polyglot Local V10 — Technical specification

## 1. Baseline and compatibility contract

V10 is based on the complete `polyglot-local-v0.9.0-github.zip` source tree (SHA-256 `f83b7321d0e0e4a2636fc88d8a8bace43eef3286d6eb96fb121ace3dff4312ac`). Preserve the existing V9 OAuth, account profiles, native YouTube / Netflix subtitle capture, manual DevTools capture, cue parsing, progressive pretranslation, native caption DOM / VTTCue rendering, selection translation, image-region capture, cancellation, queue priority, and floating toolbar.

## 2. Provider policy

ChatGPT GPT is the only translation engine in V10. The V10 runtime must not contain provider selection or fallback for Google Free, Google Cloud, Chrome on-device Translator, Gemini, or Claude. Do not add an API-key path. A non-GPT `engine` value sent to the local service is rejected.

## 3. Independent work profiles

| Work type | Chrome storage keys | Local API request fields |
| --- | --- | --- |
| Web pages and selected text | `pageModel`, `pageReasoningEffort` | `model`, `reasoningEffort`, `kind: page` |
| Video subtitles | `subtitleModel`, `subtitleReasoningEffort` | `model`, `reasoningEffort`, `kind: subtitle` |
| Selected image / comic region | `imageModel`, `imageReasoningEffort` | `model`, `reasoningEffort` on `/image` |

The three model selections and three effort selections are stored separately. During migration from V9, `model` is the legacy page model; `subtitleModel` remains the legacy subtitle model. If V10 settings are absent, migrate page model from legacy `model`, subtitle model from legacy `subtitleModel` or page model, and image model from page model. This is a one-time settings migration; no existing OAuth credentials are copied or changed.

## 4. Reasoning effort contract

The V10 UI options are `none`, `minimal`, `low`, `medium`, `high`, and `xhigh`. For example, the documented GPT-5.5 / GPT-5.6 / GPT-5.4 families expose `none`, `low`, `medium`, `high`, and `xhigh` (GPT-5.4 Pro exposes `medium`, `high`, and `xhigh`); Minimal is shown only when the live catalogue explicitly advertises it for a model. The API request must use the Responses API property:

```json
{
  "reasoning": {
    "effort": "low"
  }
}
```

The `reasoning` object is omitted when the user chooses Model default. Do not translate `none` to omission: if the model supports `none`, send the literal string `none`. Do not send a UI label; send the API enum value.

Reasoning support is model-dependent. Prefer explicit capability metadata from the model catalogue. If no explicit capability array is present, use only conservative model-family fallbacks maintained in `server/core.mjs`. Unknown models expose Model default only. Do not assume every model supports every value. The UI intentionally omits `max`, even though it is present in the broader API enum, because it is outside the user-approved V10 setting list.

The model catalogue response returns `id`, `name`, `reasoningEfforts`, and tri-state `supportsImage`. Image models marked `supportsImage: false` are disabled in the Image model selector. If image capability is unknown, the option remains selectable with a note to verify actual model support.

## 5. Cache correctness

Persistent cache file: `~/.polyglot-local/translations-v4.json`. Cache keys include account identity, model ID, reasoning effort (including the empty Model-default value), target language, work type, page scope, context, and source segment. Do not reuse V3 cache keys because V3 does not encode reasoning effort and context consistently. A legacy V3 cache file is not loaded; it is deleted only when the user explicitly clears the cache.

## 6. API and execution path

- `/models`: fetch the authorized ChatGPT model catalogue and return model IDs, names, reasoning options, and image capability metadata.
- `/translate/stream`: validate request, account authorization, model, and reasoning effort; enqueue using the existing live / urgent / normal priority queue; stream completed JSON array elements as NDJSON; persist V4 cache entries.
- `/translate`: retain the legacy non-streaming GPT route for compatibility with internal callers; apply the same model and reasoning settings.
- `/image`: accept only validated PNG/JPEG data URLs, call Responses API with image input, and apply the independent image model / reasoning effort.
- OAuth endpoints, account selection, token refresh, local pairing, origin restriction, and sign-out remain V9-derived.

## 7. Preserved subtitle behaviour

Do not simplify or rewrite `extension/subtitle-bridge.js`, `extension/capture.js`, or the native subtitle logic in `extension/content.js` as part of V10 provider removal. The 120-second rolling lookahead remains a scheduling target, not a guarantee. Optional live fallback may incur network and model latency. No DRM circumvention, video/audio capture, cookie reading, or signed URL persistence is allowed.

## 8. Acceptance criteria

1. V10 manifest version is `0.10.0`.
2. No active UI or runtime route exposes non-GPT providers or API-key configuration.
3. Web, Subtitle, and Image each store and use their own model.
4. Web, Subtitle, and Image each store and use their own reasoning effort.
5. The exact effort enum is passed to Responses API; Model default omits `reasoning`.
6. The model-specific effort selector hides unsupported options; unknown models do not get guessed capabilities.
7. Image translation uses the image model and image effort, not the web model.
8. V4 cache prevents cross-model / cross-effort / cross-context reuse.
9. V9 subtitle and page behaviours remain present.
10. Codex runs the full test suite and local deployment checks; results are recorded separately from historical V9 tests and from live-site verification.

## 9. Official references

- <https://developers.openai.com/api/docs/guides/reasoning>
- <https://developers.openai.com/api/reference/resources/responses/methods/create>
- <https://developers.openai.com/siwc/token-sharing-open-source>
