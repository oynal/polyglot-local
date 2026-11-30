import {test} from 'node:test';import assert from 'node:assert/strict';import {generateKeyPairSync,sign} from 'node:crypto';import {b64,hash,validateID,parseTranslations,readSSE,REASONING_EFFORTS,normalizeReasoningEffort,buildResponsesPayload,supportedReasoningEfforts,modelSupportsImage} from '../server/core.mjs';
const {privateKey,publicKey}=generateKeyPairSync('rsa',{modulusLength:2048});const jwks={keys:[{...publicKey.export({format:'jwk'}),kid:'k',alg:'RS256'}]};
const claims={iss:'https://auth.openai.com',aud:'a',sub:'user',nonce:'n',exp:2000};const opts={issuer:claims.iss,client:'a',nonce:'n',now:1000};function jwt(c){const p=b64(JSON.stringify({alg:'RS256',kid:'k'}))+'.'+b64(JSON.stringify(c));return p+'.'+b64(sign('RSA-SHA256',Buffer.from(p),privateKey));}
test('PKCE SHA256 known vector',()=>assert.equal(hash('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'),'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM'));
test('OIDC valid signature and claims',()=>assert.equal(validateID(jwt(claims),jwks,opts).sub,'user'));
test('OIDC rejects incorrect nonce/audience/expiration/signature',()=>{for(const patch of [{nonce:'bad'},{aud:'b'},{exp:999}])assert.throws(()=>validateID(jwt({...claims,...patch}),jwks,opts));const t=jwt(claims);assert.throws(()=>validateID(t.slice(0,t.lastIndexOf('.')+1)+b64(Buffer.alloc(256)),jwks,opts));});
test('translation arrays enforce count and nonempty strings',()=>{assert.deepEqual(parseTranslations('["你好","世界"]',2),['你好','世界']);assert.throws(()=>parseTranslations('["你好"]',2));assert.throws(()=>parseTranslations('[null]',1));});
async function* chunks(s){const a=Buffer.from(s);for(let i=0;i<a.length;i+=7)yield a.subarray(i,i+7);}
test('SSE streaming parses UTF-8 fragments and terminal completion',async()=>assert.equal(await readSSE(chunks('data: {"type":"response.output_text.delta","delta":"你好"}\r\n\r\ndata: {"type":"response.completed"}\n\n')),'你好'));
test('SSE rejects missing terminal event and late limit error',async()=>{await assert.rejects(readSSE(chunks('data: {"type":"response.output_text.delta","delta":"x"}\n\n')));await assert.rejects(readSSE(chunks('data: {"type":"response.failed","response":{"error":{"code":"subscription_sharing_usage_limit_exceeded"}}}\n\n')),/usage_limit/);});

import {segmentReader} from '../server/core.mjs';
test('incremental JSON segments emitted before completion across every character split',()=>{const expected=['第一句','quote \" and backslash \\', '第三句\n換行'];const out=[];const feed=segmentReader((i,t)=>out.push([i,t]));const raw=JSON.stringify(expected);for(const ch of raw)feed(ch);assert.deepEqual(out,expected.map((t,i)=>[i,t]));});
test('stream emits first item before closing array',()=>{const out=[];const feed=segmentReader((i,t)=>out.push(t));feed('["A",');assert.deepEqual(out,['A']);feed(' "B"');assert.deepEqual(out,['A','B']);feed(']');});


test('Responses request includes the selected reasoning effort exactly',()=>{
  const base=buildResponsesPayload({model:'gpt-test',input:'hello',instructions:'translate'});
  assert.equal('reasoning' in base,false);
  const none=buildResponsesPayload({model:'gpt-test',input:'hello',instructions:'translate',reasoningEffort:'none'});
  assert.deepEqual(none.reasoning,{effort:'none'});
  for(const effort of REASONING_EFFORTS){
    const request=buildResponsesPayload({model:'gpt-test',input:'hello',instructions:'translate',reasoningEffort:effort});
    assert.deepEqual(request.reasoning,{effort});
  }
  assert.throws(()=>buildResponsesPayload({model:'gpt-test',input:'hello',instructions:'translate',reasoningEffort:'ultra'}),/推理強度/);
});

test('model reasoning capabilities prefer explicit metadata and conservatively infer documented families',()=>{
  assert.deepEqual(supportedReasoningEfforts({slug:'gpt-6.2-astra'}),['low','medium','high','xhigh']);
  assert.deepEqual(supportedReasoningEfforts({slug:'gpt-6.1-terra'}),['none','low','medium','high','xhigh']);
  assert.deepEqual(supportedReasoningEfforts({slug:'gpt-5.6'}),['none','low','medium','high','xhigh']);
  assert.deepEqual(supportedReasoningEfforts({slug:'gpt-5.5'}),['none','low','medium','high','xhigh']);
  assert.deepEqual(supportedReasoningEfforts({slug:'gpt-5.4-pro'}),['medium','high','xhigh']);
  assert.deepEqual(supportedReasoningEfforts({slug:'custom-reasoner',supported_reasoning_efforts:['minimal','low']}),['minimal','low']);
  assert.deepEqual(supportedReasoningEfforts({slug:'custom-model'}),[]);
  assert.deepEqual(supportedReasoningEfforts({slug:'unknown',supported_reasoning_efforts:['low','high','max','ultra']}),['low','high']);
  assert.equal(normalizeReasoningEffort(''),null);
  assert.equal(REASONING_EFFORTS.includes('xhigh'),true);
});

test('image capability metadata is tri-state when catalogue omits modality information',()=>{
  assert.equal(modelSupportsImage({input_modalities:['text','image']}),true);
  assert.equal(modelSupportsImage({input_modalities:['text','input_image']}),true);
  assert.equal(modelSupportsImage({capabilities:{vision:false}}),false);
  assert.equal(modelSupportsImage({slug:'unknown'}),null);
});
