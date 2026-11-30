"""Regression: missing track, pending prefs, in-flight stop, late response, strict mode."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content('<video style="width:640px;height:360px"></video><div class="player-timedtext"><span>안녕하세요</span></div>')
    page.evaluate('''()=>{window.calls=[];window.disconnects=0;window.prefsDelay=0;window.lastMessage=null;window.chrome={runtime:{onMessage:{addListener:f=>window.handler=f},sendMessage:m=>new Promise(r=>setTimeout(()=>r(m.type==='bridge'?{ok:true}:{target:'zh-TW',toolbarEnabled:true}),m.type==='prefs'?prefsDelay:0)),connect:()=>{let msg,dis,closed=false;return {onMessage:{addListener:f=>msg=f},onDisconnect:{addListener:f=>dis=f},disconnect(){if(closed)return;closed=true;disconnects++;dis?.()},postMessage(m){calls.push(m);lastMessage=msg;setTimeout(()=>{if(!closed){m.items.forEach((t,i)=>msg({index:i,text:'譯：'+t}));msg({done:true});}},250)}}}}};window.cmd=(command,extra={})=>{let response;handler({type:'command',command,...extra},{},x=>response=x);return response};}''')
    page.add_script_tag(content=(ROOT/'extension/content.js').read_text().replace('const host=location.hostname;',"const host='www.netflix.com';"))
    page.evaluate("cmd('subMode',{mode:'bilingual'})")
    page.wait_for_function("document.querySelector('.player-timedtext').textContent.includes('譯：안녕하세요')")
    assert page.evaluate("calls.length===1 && calls[0].kind==='subtitle'")
    assert page.evaluate("cmd('state').subStatus.includes('備援')")
    assert page.evaluate("cmd('stopSub').ok && !cmd('state').subEnabled && cmd('state').subMode==='original'")
    assert page.locator('.player-timedtext').inner_text()=='안녕하세요'
    assert page.locator('[data-substatus]').inner_text()=='字幕翻譯已停止'
    page.evaluate("document.querySelector('.player-timedtext span').textContent='새 자막'")
    page.wait_for_timeout(400);assert page.evaluate('calls.length')==1
    print('PASS: Netflix native DOM fallback, stop restores text/status and blocks next cue')
    page.evaluate("prefsDelay=350;cmd('subMode',{mode:'bilingual'})")
    page.wait_for_timeout(60)
    page.evaluate("cmd('stopSub')")
    page.wait_for_timeout(450);assert page.evaluate('calls.length')==1
    print('PASS: stop while preferences pending prevents new network request')
    page.evaluate("prefsDelay=0;cmd('subMode',{mode:'bilingual'})")
    page.wait_for_function('calls.length===2')
    d=page.evaluate('disconnects')
    page.evaluate("cmd('stopSub');lastMessage({index:0,text:'遲到譯文'})")
    assert page.evaluate('disconnects')==d+1
    page.wait_for_timeout(350);assert page.locator('.player-timedtext').inner_text()=='새 자막'
    assert page.evaluate('calls.length')==2
    print('PASS: in-flight stream cancelled, stale result ignored')
    page.evaluate("cmd('subFallback',{enabled:false});cmd('subMode',{mode:'bilingual'})")
    page.wait_for_timeout(400);assert page.evaluate('calls.length')==2
    assert page.evaluate("cmd('state').subStatus.includes('嚴格模式')")
    print('PASS: strict pre-read-only mode never sends live fallback')
    browser.close()
