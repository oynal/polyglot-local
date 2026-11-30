# Privacy notice / 隱私說明 — V10.1

Polyglot Local V10.1 is a local-first Chrome extension. Web-page and video-subtitle translation can use one of three user-selected engines: ChatGPT GPT, Google Free, or Chrome's on-device Translator API. Image / comic OCR remains GPT-only.

- **GPT:** page text, selected text, subtitles, and selected image regions are sent to OpenAI only when the user selects GPT and invokes the corresponding translation action. OAuth credentials and account metadata are stored locally in `~/.polyglot-local/state.json`.
- **Google Free:** only the text submitted for translation is sent over HTTPS to `translate.googleapis.com` when the user explicitly selects Google Free. This is an unauthenticated public web endpoint, not the official paid Google Cloud Translation API. It may be rate-limited or changed without notice. No cookies, ChatGPT tokens, or page URLs are intentionally attached. Do not use it for confidential or regulated content.
- **Chrome Local:** the built-in Translator API downloads language model data as needed. Once the model is available, the text to translate is processed on-device and is not sent to Google or OpenAI by the translation operation. Language pair availability is controlled by Chrome.
- **No automatic provider fallback:** a Google Free failure does not trigger GPT or another paid provider. A Chrome Local unsupported language pair fails visibly rather than silently sending text to a cloud provider.
- The local companion service binds only to `127.0.0.1:18765` and requires the extension pairing code. It is used for GPT and Google Free. Chrome Local page / subtitle translation can run without the companion service or ChatGPT login.
- The V10.1 persistent translation cache is stored in `~/.polyglot-local/translations-v4.json`. It is local and not application-encrypted. Cache entries may contain translated text. Clear it from the options page.
- The extension stores the local pairing code and preferences in Chrome storage. It does not read ChatGPT web cookies.
- GPT model settings are stored independently for Web, Subtitle, and Image translation. The selected reasoning effort is sent to the Responses API as `reasoning.effort`; choosing Model default omits the parameter.
- There is no deliberate application telemetry. Provider privacy policies, retention rules, account controls, and applicable terms govern requests sent to OpenAI or Google.

To clear the translation cache, use the options page. To remove local OAuth data, stop the companion service and remove `~/.polyglot-local/` after signing out. Signing out attempts provider revocation; verify access in your ChatGPT account settings if needed.

## Provider references

- [OpenAI Privacy Policy](https://openai.com/policies/privacy-policy/)
- [Sign in with ChatGPT for open-source apps](https://developers.openai.com/siwc/token-sharing-open-source)
- [Responses API — create a model response](https://developers.openai.com/api/reference/resources/responses/methods/create)
- [Chrome built-in AI APIs](https://developer.chrome.com/docs/ai/built-in-apis)
- [Chrome Translator API](https://developer.chrome.com/docs/ai/translator-api)
