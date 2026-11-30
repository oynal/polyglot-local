import {createHash, createPublicKey, verify} from 'node:crypto';
export const b64 = x => Buffer.from(x).toString('base64url');
export const hash = x => b64(createHash('sha256').update(x).digest());

export const REASONING_EFFORTS = Object.freeze(['none','minimal','low','medium','high','xhigh']);

// Prefer explicit capability metadata supplied by the model catalogue. The
// family fallback is deliberately conservative and only covers documented
// OpenAI model families; unknown models use the provider default.
export function supportedReasoningEfforts(model) {
  const candidates = [
    model?.supported_reasoning_efforts,
    model?.reasoning_efforts,
    model?.reasoning?.efforts,
    model?.reasoning?.effort?.enum,
    model?.reasoning?.effort?.values,
    model?.reasoning_effort_options,
    model?.capabilities?.reasoning_efforts,
    model?.capabilities?.reasoning?.efforts,
    model?.metadata?.supported_reasoning_efforts,
  ];
  const advertised = candidates.find(Array.isArray);
  if (advertised) return [...new Set(advertised.filter(x => REASONING_EFFORTS.includes(x)))];

  const id = String(model?.slug || model?.id || model?.model || model || '').toLowerCase();
  if (/gpt-6\.2-(?:astra|sol)(?:-|$)/.test(id)) return ['low','medium','high','xhigh'];
  if (/gpt-6\.1-sol(?:-|$)/.test(id)) return ['low','medium','high','xhigh'];
  if (/gpt-6\.1-terra(?:-|$)|gpt-6(?:\.\d+)?-luna(?:-|$)/.test(id)) return ['none','low','medium','high','xhigh'];
  if (/gpt-5\.4-pro(?:-|$)/.test(id)) return ['medium','high','xhigh'];
  if (/gpt-5\.(?:2|4|5|6)(?:-|$)/.test(id)) return ['none','low','medium','high','xhigh'];
  if (/^o[34](?:-|$)/.test(id)) return ['low','medium','high'];
  return [];
}

export function normalizeReasoningEffort(value) {
  if (value === undefined || value === null || value === '') return null;
  if (!REASONING_EFFORTS.includes(value)) throw Error('不支援的推理強度設定');
  return value;
}

export function buildResponsesPayload({model,input,instructions,reasoningEffort}) {
  const payload = {model,input,instructions,store:false,stream:true};
  const effort = normalizeReasoningEffort(reasoningEffort);
  if (effort !== null) payload.reasoning = {effort};
  return payload;
}

export function modelSupportsImage(model) {
  const modalities = model?.input_modalities || model?.modalities || model?.capabilities?.input_modalities;
  if (Array.isArray(modalities)) return modalities.some(x => ['image','image_url','input_image','vision'].includes(x));
  if (typeof model?.supports_vision === 'boolean') return model.supports_vision;
  if (typeof model?.capabilities?.vision === 'boolean') return model.capabilities.vision;
  if (typeof model?.vision === 'boolean') return model.vision;
  return null;
}

export function validateID(token, jwks, {issuer, client, nonce, now=Date.now()/1000}) {
  const p = token.split('.'); if(p.length!==3) throw Error('Invalid ID token');
  const [head, body] = p.slice(0,2).map(x=>JSON.parse(Buffer.from(x,'base64url')));
  const algs={RS256:['RSA','RSA-SHA256'],RS384:['RSA','RSA-SHA384'],RS512:['RSA','RSA-SHA512'],ES256:['EC','sha256']};
  const alg=algs[head.alg]; if(!alg) throw Error('Unsupported ID token signing algorithm');
  const key=jwks.keys.find(k=>k.kid===head.kid && k.kty===alg[0] && (!k.alg||k.alg===head.alg) && (!k.use||k.use==='sig'));
  if(!key || !verify(alg[1],Buffer.from(p[0]+'.'+p[1]),{key:createPublicKey({key,format:'jwk'}),...(head.alg==='ES256'?{dsaEncoding:'ieee-p1363'}:{})},Buffer.from(p[2],'base64url'))) throw Error('Invalid ID token signature');
  const aud=Array.isArray(body.aud)?body.aud:[body.aud];
  if(body.iss!==issuer || !aud.includes(client) || (aud.length>1&&body.azp!==client) || (body.azp&&body.azp!==client) || !Number.isFinite(body.exp) || body.exp<=now || (body.nbf&&body.nbf>now+30) || body.nonce!==nonce || typeof body.sub!=='string'||!body.sub) throw Error('Invalid ID token claims');
  return body;
}
export function parseTranslations(s,n){
  const raw=s.trim().replace(/^```(?:json)?\s*/i,'').replace(/\s*```$/,'');
  const a=JSON.parse(raw); if(!Array.isArray(a)||a.length!==n||!a.every(x=>typeof x==='string'&&x.trim())) throw Error('翻譯格式不符合要求，請重試。'); return a;
}
export async function readSSE(body,onDelta=()=>{}){
  let buf='',out='',done=false; const decoder=new TextDecoder();
  const event=block=>{const line=block.split(/\r?\n/).filter(x=>x.startsWith('data:')).map(x=>x.slice(5).trimStart()).join('\n'); if(!line||line==='[DONE]')return; const e=JSON.parse(line); if(e.type==='response.output_text.delta'){out+=e.delta;onDelta(e.delta);} if(e.type==='response.completed'){done=true;if(!out)out=(e.response?.output||[]).flatMap(x=>x.content||[]).filter(x=>x.type==='output_text').map(x=>x.text).join('');} if(['response.failed','response.incomplete','error'].includes(e.type))throw Error(e.response?.error?.code||e.code||e.response?.incomplete_details?.reason||'Inference failed');};
  for await(const bytes of body){buf+=decoder.decode(bytes,{stream:true});let m;while((m=/\r?\n\r?\n/.exec(buf))){event(buf.slice(0,m.index));buf=buf.slice(m.index+m[0].length);}}buf+=decoder.decode();if(buf.trim())event(buf);if(!done)throw Error('回應未完整結束');return out;
}

// Emit only complete JSON strings at their original array index, not partial tokens.
export function segmentReader(onItem){let buffer='',pos=0,index=0,started=false,ended=false;return chunk=>{buffer+=chunk;if(!started){const m=/^\s*(?:```(?:json)?\s*)?\[/.exec(buffer);if(!m)return;pos=m[0].length;started=true;}while(!ended){while(/\s/.test(buffer[pos]||''))pos++;if(buffer[pos]===']'){ended=true;return;}if(index){if(buffer[pos]!==',')return;let p=pos+1;while(/\s/.test(buffer[p]||''))p++;if(buffer[p]!=='"')return;pos=p;}else if(buffer[pos]!=='"')return;let end=pos+1;for(;end<buffer.length;end++){if(buffer[end]==='\\'){end++;continue;}if(buffer[end]==='"')break;}if(end>=buffer.length){if(index){let p=pos-1;while(/\s/.test(buffer[p]||''))p--;pos=p;}return;}const value=JSON.parse(buffer.slice(pos,end+1));if(typeof value!=='string'||!value.trim())throw Error('Empty translation');onItem(index++,value);pos=end+1;}};}
