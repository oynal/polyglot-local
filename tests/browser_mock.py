"""Browser DOM integration with mocked inference. Run: python tests/browser_mock.py (Playwright + Chromium required)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
SITE=os.environ.get('PL_TEST_SITE','youtube')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content('''<html><head><title>Mock video</title></head><body><nav><p>Navigation</p></nav><main><p id="article">Hello <a id="link" href="#">world</a>!</p><p id="second">Another paragraph.</p></main><aside><p id="extra">Outside content.</p></aside><video style="width:640px;height:360px;background:#333"></video><div class="ytp-caption-window-container player-timedtext-text-container">Hello subtitle</div></body></html>''')
    page.evaluate('''()=>{window.calls=[];window.partialShown=false;window.active=0;window.maxActive=0;window.chrome={runtime:{onMessage:{addListener:f=>window.handler=f},sendMessage:async m=>{if(m.type==='prefs')return {target:'zh-TW',hybrid:true};if(m.type==='bridge')return {ok:true};calls.push(m);return {translations:m.items.map(t=>'譯：'+t)}},connect:()=>{let msg,dis,closed=false,active=false;return {onMessage:{addListener:f=>msg=f},onDisconnect:{addListener:f=>dis=f},disconnect(){if(closed)return;closed=true;if(active){active=false;window.active--;}dis?.();},postMessage(m){calls.push(m);window.active++;active=true;window.maxActive=Math.max(window.maxActive,window.active);m.items.forEach((t,i)=>setTimeout(()=>{if(!closed){msg({index:i,text:'譯：'+t});if(m.kind==='page'&&i===0&&m.items.length>1&&document.querySelectorAll('.polyglot-translation').length===1)window.partialShown=true;}},35+i*120));setTimeout(()=>{if(!closed)msg({done:true});},35+m.items.length*120);}}}}};window.cmd=(command,mode,scope)=>handler({type:'command',command,mode,scope},{},()=>{});window.originalLink=document.querySelector('#link');}''')
    page.add_script_tag(content=(ROOT/'extension/content.js').read_text().replace('const host=location.hostname;',f"const host='www.{SITE}.com';"))
    page.evaluate("cmd('page','bilingual','smart')")
    page.wait_for_selector('#article .polyglot-translation')
    assert page.locator('#article').inner_text()=='Hello world!\n譯：Hello world!'
    assert page.locator('#article .polyglot-translation a').count()==1
    assert page.evaluate('partialShown'), 'first segment should appear before batch finishes'
    page.wait_for_selector('#second .polyglot-translation')
    assert page.locator('#extra .polyglot-translation').count()==0
    print('PASS: smart page bilingual output and content scope')
    page.evaluate("cmd('pageMode','translated')")
    assert page.locator('#article').inner_text()=='譯：Hello world!'
    page.evaluate("cmd('pageMode','original')")
    assert page.locator('#article').inner_text()=='Hello world!'
    assert page.evaluate("document.querySelector('#link')===originalLink")
    n=page.evaluate('calls.length')
    page.evaluate("cmd('pageMode','bilingual')")
    page.wait_for_timeout(800)
    assert page.evaluate('calls.length')==n
    print('PASS: three page modes, original node identity, cached switching')
    page.evaluate("document.querySelector('main').insertAdjacentHTML('beforeend','<p id=new>Dynamic paragraph</p>')")
    page.wait_for_selector('#new .polyglot-translation')
    print('PASS: newly inserted dynamic paragraph translated')
    page.evaluate("cmd('page','bilingual','full')")
    page.wait_for_selector('#extra .polyglot-translation')
    print('PASS: full page scope')
    page.evaluate("""()=>{const v=document.querySelector('video');let paused=false;Object.defineProperty(v,'paused',{get:()=>paused});v.pause=()=>{paused=true;window.holds=(window.holds||0)+1;};v.play=()=>{paused=false;window.resumes=(window.resumes||0)+1;return Promise.resolve();};window.trackData={type:'PL_V3_TRACK',route:location.href,language:'en',key:'mock',complete:true,chosen:true,cues:[{start:0,end:3,text:'Hello subtitle'},{start:5,end:8,text:'New subtitle'},{start:180,end:185,text:'Far future timed'}]};}""")
    page.evaluate("cmd('subMode','bilingual')")
    page.evaluate("window.postMessage(trackData,'*')")
    page.wait_for_function("document.querySelector('.ytp-caption-window-container').textContent.includes('譯：Hello subtitle')")
    page.wait_for_function("calls.some(m=>m.kind==='subtitle'&&m.items.includes('New subtitle'))")
    page.wait_for_timeout(350)
    assert page.evaluate("!window.holds && !window.resumes")
    root=page.locator('.ytp-caption-window-container')
    assert root.inner_text()=='Hello subtitle\n譯：Hello subtitle'
    assert page.locator('[data-pl-hide-native]').count()==0
    assert not page.evaluate("calls.some(m=>m.kind==='subtitle'&&m.items.includes('Far future timed'))")
    print('PASS: near-term track translated, playback uninterrupted, no separate subtitle overlay')
    n=page.evaluate('calls.length')
    page.evaluate("cmd('subMode','translated')")
    assert root.inner_text()=='譯：Hello subtitle'
    page.evaluate("cmd('subMode','original')")
    assert root.inner_text()=='Hello subtitle'
    page.evaluate("cmd('subMode','bilingual')")
    page.wait_for_timeout(300)
    assert page.evaluate('calls.length')==n
    print('PASS: native three modes, restored text, no repeated requests')
    page.evaluate("document.querySelector('.ytp-caption-window-container').textContent='New subtitle'")
    page.wait_for_function("document.querySelector('.ytp-caption-window-container').textContent.includes('譯：New subtitle')")
    assert page.evaluate('calls.length')==n
    print('PASS: next native subtitle uses pretranslated text without a network request')
    benchmark=page.evaluate("""async()=>{const el=document.querySelector('.ytp-caption-window-container');const times=[];for(let i=0;i<80;i++){const text=i%2?'New subtitle':'Hello subtitle';const start=performance.now();el.textContent=text;await new Promise((resolve,reject)=>{const timeout=setTimeout(()=>{ob.disconnect();reject(Error('cached subtitle did not render'))},1000);const ob=new MutationObserver(()=>{if(el.textContent.includes('譯：'+text)){clearTimeout(timeout);ob.disconnect();resolve();}});ob.observe(el,{subtree:true,childList:true,characterData:true});});times.push(performance.now()-start);await new Promise(r=>setTimeout(r,0));}let state;handler({type:'command',command:'state'},{},r=>state=r);return {p95:times.sort((a,b)=>a-b)[75],max:Math.max(...times),n:times.length,diagnostic:state.subDiagnostics};}""")
    assert page.evaluate('calls.length')==n
    print(f"PASS: 80 cached native cue changes, no network calls; mutation-to-observed DOM p95={benchmark['p95']:.2f}ms, max={benchmark['max']:.2f}ms; internal diagnostic p95={benchmark['diagnostic']['syncP95']}ms")

    page.evaluate("handler({type:'command',command:'subFallback',enabled:false},{},()=>{});document.querySelector('.ytp-caption-window-container').textContent='Unknown line'")
    page.wait_for_timeout(300)
    assert root.inner_text()=='Unknown line'
    assert page.evaluate('calls.length')==n
    print('PASS: unmatched subtitle remains original, no late or stale translation')
    page.evaluate("""()=>{const v=document.querySelector('video');Object.defineProperty(v,'currentTime',{configurable:true,get:()=>179});v.dispatchEvent(new Event('seeking'));}""")
    page.wait_for_function("calls.some(m=>m.kind==='subtitle'&&m.items.includes('Far future timed'))")
    print('PASS: seek reprioritizes future subtitle outside initial 120s window')
    page.evaluate("""()=>{const v=document.querySelector('video');Object.defineProperty(v,'currentTime',{configurable:true,get:()=>0});v.dispatchEvent(new Event('seeked'));}""")
    page.evaluate("cmd('pageMode','translated');cmd('clear')")
    assert page.locator('#article').inner_text()=='Hello world!'
    assert page.evaluate("document.querySelector('#link')===originalLink")
    assert page.locator('[data-polyglot-local],[data-pl-hide-native]').count()==0
    print('PASS: clear restores original page and subtitles')
    # Test native HTML5 cues independently, including future cue mutation/restoration.
    page.evaluate("""()=>{document.querySelector('.ytp-caption-window-container').remove();const v=document.querySelector('video');const t=v.addTextTrack('subtitles','English','en');t.mode='showing';t.addCue(new VTTCue(0,3,'First timed'));t.addCue(new VTTCue(80,85,'Far timed'));window.mockTrack=t;}""")
    page.evaluate("cmd('subMode','bilingual')")
    page.wait_for_function("mockTrack.cues[1].text==='Far timed\\n譯：Far timed'")
    page.evaluate("cmd('subMode','original')")
    assert page.evaluate('mockTrack.cues[1].text')=='Far timed'
    print('PASS: native HTML5 future cues edited in place and restored')
    browser.close()
