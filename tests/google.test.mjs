import {test} from 'node:test';
import assert from 'node:assert/strict';
import {pieces,parseFree,freeTranslate,freeSubtitleBatch} from '../server/google.mjs';

test('Google Free chunks long Unicode text and sends no credentials',async()=>{
  const source='你好😀'.repeat(1000);let reconstructed='';
  const result=await freeTranslate(source,'zh-TW',undefined,async(url,options)=>{
    assert.equal(url.origin,'https://translate.googleapis.com');
    assert.equal(url.searchParams.get('tl'),'zh-TW');
    assert.equal(url.searchParams.get('sl'),'auto');
    assert.equal(options.credentials,'omit');
    assert.equal(options.headers.Accept,'application/json');
    const q=url.searchParams.get('q');assert.ok(encodeURIComponent(q).length<=5500);reconstructed+=q;
    return new Response(JSON.stringify([[[q]]]));
  });
  assert.equal(reconstructed,source);assert.equal(result,source);assert.ok(pieces(source).length>1);
});

test('Google Free parses concatenated segments and rejects malformed or empty replies',()=>{
  assert.equal(parseFree([[['你好'],['世界']]]),'你好世界');
  assert.throws(()=>parseFree([]),/格式/);
  assert.throws(()=>parseFree([[['']]]),/沒有譯文/);
});

test('Google Free surfaces HTTP rate limits without silent provider fallback',async()=>{
  await assert.rejects(freeTranslate('hello','zh-TW',undefined,async()=>new Response('',{status:429})),/HTTP 429/);
});

test('subtitle batch preserves cue order using explicit markers and falls back when markers are damaged',async()=>{
  let calls=0;
  const result=await freeSubtitleBatch(['Alpha','Beta','Gamma'],'zh-TW',undefined,async url=>{
    calls++;const q=url.searchParams.get('q');
    const translated=q.replace(/\[\[PL(\d+)\]\]\n([^\n]+)\n/g,(_,id,text)=>`[[PL${id}]]\nT:${text}\n`);
    return new Response(JSON.stringify([[[translated]]]));
  });
  assert.deepEqual(result,['T:Alpha','T:Beta','T:Gamma']);assert.equal(calls,1);
  calls=0;
  const fallback=await freeSubtitleBatch(['A','B'],'zh-TW',undefined,async url=>{
    calls++;const q=url.searchParams.get('q');
    return new Response(JSON.stringify([[[q.includes('[[PL')?'damaged':'T:'+q]]]));
  });
  assert.deepEqual(fallback,['T:A','T:B']);assert.equal(calls,3);
});
