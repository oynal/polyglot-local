# Contributing

1. Fork and branch from the default branch. Keep runtime changes focused and add a mock regression test.
2. Install Node.js 22+ and run `node --test tests/*.test.mjs` from the root; the integration test uses local port 18765, so stop the running companion service first.
3. Check syntax with `node --check` for changed JavaScript files.
4. Optional browser mocks: install Python Playwright (`python -m pip install playwright`), run `python -m playwright install chromium`, set `CHROMIUM_PATH` to the installed Chromium executable (scripts default to `/usr/bin/chromium`), and run individual `python tests/*_mock.py` files separately. Tests use simulated providers and DOM, not live accounts.
5. For platform bugs, specify Chrome/OS versions, site, caption language, engine, and sanitized diagnostics. Do not attach raw HAR, signed URLs, credentials, or private content.

By submitting a contribution, you agree to license your contribution under the project's MIT license. Do not submit third-party code unless its license is compatible and required notices are preserved.
