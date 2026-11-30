# Privacy notice / 隱私說明 — V10

Polyglot Local V10 is a local-first Chrome extension. Its only translation provider is ChatGPT GPT through the official Sign in with ChatGPT OAuth flow and the OpenAI Responses API. It does not use Google translation endpoints, Google Cloud Translation, Chrome on-device translation, Gemini, Claude, or user-supplied API keys.

- Page text and selected text are sent to OpenAI only when the user starts page or selection translation.
- Subtitle text is temporarily captured in the active YouTube / Netflix page context. It is sent to OpenAI only when subtitle translation is enabled.
- The user-selected image region is sent to OpenAI for image translation when the image command is invoked. A vision-capable model is required.
- The local companion service binds only to `127.0.0.1:18765` and requires the extension's pairing code. Do not expose it to a public network.
- OAuth account metadata and credentials are stored in `~/.polyglot-local/state.json`. The V10 persistent translation cache is stored in `~/.polyglot-local/translations-v4.json`. A legacy V9 `translations-v3.json` file, if present, is not read by V10; it is removed when the user explicitly chooses Clear cache. These files are local and are not application-encrypted. Cache entries include translated text and may contain sensitive content.
- The extension stores the local pairing code and preferences in Chrome storage. It does not read ChatGPT web cookies.
- The V10 model settings are stored independently for Web, Subtitle, and Image translation. The selected reasoning effort is sent to the Responses API as `reasoning.effort`; choosing Model default omits the parameter.
- There is no deliberate application telemetry. OpenAI's service privacy policy, retention rules, account controls, and applicable terms govern requests sent to OpenAI.

To clear the translation cache, use the options page. To remove local OAuth data, stop the companion service and remove `~/.polyglot-local/` after signing out. Signing out attempts provider revocation; verify access in your ChatGPT account settings if needed.

## Provider references

- [OpenAI Privacy Policy](https://openai.com/policies/privacy-policy/)
- [Sign in with ChatGPT for open-source apps](https://developers.openai.com/siwc/token-sharing-open-source)
- [Responses API — create a model response](https://developers.openai.com/api/reference/resources/responses/methods/create)
- [Reasoning models and reasoning effort](https://developers.openai.com/api/docs/guides/reasoning)
