import {test} from 'node:test';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

test('loopback service: pairing, origin restriction, OAuth and GPT-only guard',async()=>{
  const home=fs.mkdtempSync(path.join(os.tmpdir(),'polyglot-v10-test-'));
  const proc=spawn(process.execPath,['server/server.mjs'],{env:{...process.env,HOME:home,USERPROFILE:home},stdio:['ignore','pipe','pipe']});
  try{
    await new Promise((resolve,reject)=>{const t=setTimeout(()=>reject(Error('server startup timeout')),5000);proc.once('exit',code=>{clearTimeout(t);reject(Error('server exited '+code));});proc.stdout.once('data',()=>{clearTimeout(t);resolve();});});
    const state=JSON.parse(fs.readFileSync(path.join(home,'.polyglot-local/state.json')));
    const base='http://127.0.0.1:18765',header={'X-Polyglot-Key':state.pair,'Content-Type':'application/json'};
    assert.equal((await fetch(base+'/status')).status,401);
    assert.equal((await fetch(base+'/status',{headers:{...header,Origin:'https://evil.example'}})).status,403);
    const status=await(await fetch(base+'/status',{headers:header})).json();
    assert.equal(status.connected,false);
    assert.equal('googleCloudConfigured' in status,false);
    const auth=await(await fetch(base+'/auth/start',{method:'POST',headers:header,body:'{}'})).json();
    const url=new URL(auth.url);
    assert.equal(url.origin,'https://auth.openai.com');
    assert.equal(url.searchParams.get('client_id'),'dynamic_agent_client');
    assert.equal(url.searchParams.get('redirect_uri'),base+'/auth/callback');
    assert.ok(url.searchParams.get('scope').includes('chatgpt.tokens.use.direct'));
    assert.ok(url.searchParams.get('code_challenge'));
    assert.equal((await fetch(base+'/auth/callback?state=bad&code=x')).status,400);
    const models=await fetch(base+'/models',{method:'POST',headers:header,body:'{}'});
    assert.equal(models.status,400);
    assert.match((await models.json()).error,/登入/);
    const other=await fetch(base+'/translate/stream',{method:'POST',headers:header,body:JSON.stringify({engine:'google-free',items:['Hello'],model:'test',target:'zh-TW'})});
    assert.equal(other.status,400);
    assert.match((await other.json()).error,/僅支援 ChatGPT GPT/);
    const stream=await fetch(base+'/translate/stream',{method:'POST',headers:header,body:JSON.stringify({engine:'gpt',items:['Hello'],model:'test',target:'zh-TW',reasoningEffort:'low'})});
    assert.equal(stream.status,400);
    assert.match((await stream.json()).error,/請先登入/);
    const invalidEffort=await fetch(base+'/translate/stream',{method:'POST',headers:header,body:JSON.stringify({engine:'gpt',items:['Hello'],model:'test',target:'zh-TW',reasoningEffort:'ultra'})});
    assert.equal(invalidEffort.status,400);
    assert.match((await invalidEffort.json()).error,/推理強度/);
  }finally{
    if(proc.exitCode===null&&proc.signalCode===null){proc.kill();await new Promise(resolve=>proc.once('exit',resolve));}
    fs.rmSync(home,{recursive:true,force:true});
  }
});
