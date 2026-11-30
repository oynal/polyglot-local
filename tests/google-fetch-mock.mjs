// Test-only fetch stub. Never used by production code; no real external calls.
const originalFetch = globalThis.fetch;
globalThis.fetch = async (input, options = {}) => {
  const url = new URL(input);
  if (url.hostname === 'translate.googleapis.com') {
    const q = url.searchParams.get('q') || '';
    if (q === 'rate-limit') return new Response('', { status: 429 });
    const translated = q.replace(/\[\[PL(\d+)\]\]\n([^\n]+)\n/g, (_, id, text) => `[[PL${id}]]\nFREE:${text}\n`);
    return new Response(JSON.stringify([[[translated.startsWith('FREE:') || translated.includes('[[PL') ? translated : `FREE:${translated}`]]]));
  }
  if (url.hostname === '127.0.0.1') return originalFetch(input, options);
  throw Error('Unexpected external request in test: ' + url.hostname);
};
