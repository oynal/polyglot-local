# Privacy notice / 隱私說明

Polyglot Local v0.9.0 runs an extension and, a local companion service. There is no maintainer-operated account database or translation server in this version. This is a technical privacy notice for the GitHub preview, not a Chrome Web Store compliance certification.

- On user-requested translation, page text, caption text and contextual text may be sent to OpenAI; selected image regions may be sent to OpenAI for image translation. OpenAI privacy policies and retention rules apply.
- The local OAuth service stores account metadata and credentials in `~/.polyglot-local/state.json`. The translation cache resides in the same directory. These are local files, not encrypted by the application; Unix permissions restrict newly created credential files. Extension preferences and pairing information reside in Chrome storage.
- The optional DevTools panel reads matching caption responses on the inspected tab when manually enabled. It is not intended to collect cookies or signed URL parameters. Caption contents may subsequently be translated using ChatGPT.
- Use the options page to clear translation cache or sign out. Stop the companion service and remove its local data directory if you wish to remove remaining local data, then uninstall the extension. Signing out attempts provider revocation; verify access in your provider account if necessary.
- Do not publish credentials, logs with secrets, or private translated text in issue reports. There is no application telemetry deliberately added by this project.

## Provider references

- [OpenAI privacy policy](https://openai.com/policies/privacy-policy/)
- [Chrome Translator API](https://developer.chrome.com/docs/ai/translator-api)

This notice should be reviewed and updated by the maintainer before public store publication.
