// Google Free uses the public web translation endpoint, not the paid Google Cloud API.
// It is unauthenticated and may be rate-limited or changed without notice.
export function pieces(text) {
  const chars = Array.from(text);
  const out = [];
  while (chars.length) {
    let n = Math.min(1200, chars.length);
    while (n > 1 && encodeURIComponent(chars.slice(0, n).join('')).length > 5500) n = Math.floor(n * 0.8);
    out.push(chars.splice(0, n).join(''));
  }
  return out;
}

export function parseFree(value) {
  if (!Array.isArray(value?.[0])) throw Error('Google 免費介面回應格式不符');
  const text = value[0].map(part => Array.isArray(part) && typeof part[0] === 'string' ? part[0] : '').join('');
  if (!text.trim()) throw Error('Google 免費介面沒有譯文');
  return text;
}

async function getJSON(url, signal, fetcher) {
  const requestSignal = signal
    ? AbortSignal.any([signal, AbortSignal.timeout(25000)])
    : AbortSignal.timeout(25000);
  const response = await fetcher(url, {
    signal: requestSignal,
    redirect: 'error',
    credentials: 'omit',
    headers: { Accept: 'application/json' }
  });
  if (!response.ok) throw Error(`Google 免費翻譯 HTTP ${response.status}（沒有自動切換至 GPT 或其他付費服務）`);
  return response.json();
}

export async function freeTranslate(text, target, signal, fetcher = fetch) {
  if (typeof text !== 'string' || !text.trim()) throw Error('Google 免費翻譯收到空白文字');
  if (!['zh-TW', 'en', 'ja', 'ko'].includes(target)) throw Error('Google 免費翻譯不支援此目標語言');
  let result = '';
  for (const chunk of pieces(text)) {
    signal?.throwIfAborted();
    const url = new URL('https://translate.googleapis.com/translate_a/single');
    url.search = new URLSearchParams({ client: 'gtx', sl: 'auto', tl: target, dt: 't', q: chunk });
    result += parseFree(await getJSON(url, signal, fetcher));
  }
  return result;
}

// Batch subtitle cues with explicit markers. If the unofficial endpoint alters
// markers, fall back to individual cues so one bad response cannot shift indexes.
export async function freeSubtitleBatch(items, target, signal, fetcher = fetch) {
  const out = [];
  let index = 0;
  while (index < items.length) {
    signal?.throwIfAborted();
    const group = [];
    let payload = '';
    while (index < items.length && group.length < 8) {
      const text = items[index];
      if (/\[\[PL\d+\]\]/i.test(text)) break;
      const next = payload + `[[PL${group.length}]]\n${text}\n`;
      if (pieces(next).length !== 1) break;
      group.push(text);
      payload = next;
      index++;
    }
    if (!group.length || group.length === 1) {
      const one = group[0] ?? items[index++];
      out.push(await freeTranslate(one, target, signal, fetcher));
      continue;
    }
    const translated = await freeTranslate(payload, target, signal, fetcher);
    const markers = [...translated.matchAll(/\[\[PL(\d+)\]\]/g)];
    const valid = markers.length === group.length
      && !translated.slice(0, markers[0]?.index).trim()
      && markers.every((match, i) => Number(match[1]) === i);
    const result = valid
      ? markers.map((match, i) => translated.slice(match.index + match[0].length, markers[i + 1]?.index ?? translated.length).trim())
      : [];
    if (valid && result.every(Boolean)) out.push(...result);
    else for (const text of group) out.push(await freeTranslate(text, target, signal, fetcher));
  }
  return out;
}
