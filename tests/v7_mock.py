"""V7 regression fixtures: playback manifest, native centering, live playback, persistent panel."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content('<html><body></body></html>')
    page.evaluate('''()=>{window.tracks=[];window.fetchRequests=[];window.netflix={appContext:{state:{playerApp:{getAPI:()=>({videoPlayer:{getAllPlayerSessionIds:()=>['watch-1234'],getVideoPlayerBySessionId:()=>({getTimedTextTrack:()=>({trackId:'ko-track',language:'ko'})})}})}}}};window.addEventListener('message',e=>{if(e.data?.type==='PL_V3_TRACK')tracks.push(e.data);if(e.data?.type==='PL_NETFLIX_FETCH'){fetchRequests.push(e.data.url);window.postMessage({type:'PL_NETFLIX_RESULT',route:location.href,id:e.data.id,raw:'<tt xmlns="http://www.w3.org/ns/ttml" xmlns:ttp="http://www.w3.org/ns/ttml#parameter" ttp:tickRate="10000000"><body><div><p begin="10000000t" end="30000000t">첫 문장</p><p begin="50000000t" end="80000000t">다음 문장</p></div></body></tt>'},"*");}})}''')
    page.add_script_tag(content=(ROOT/'extension/subtitle-bridge.js').read_text().replace('const host=location.hostname;',"const host='www.netflix.com';").replace(',location.origin)',',"*")'))
    page.evaluate('''()=>JSON.parse(JSON.stringify({result:{textTracks:[{trackId:'en-track',language:'en',ttDownloadables:{'webvtt-lssdh-ios8':{downloadUrls:{1:'https://a.nflxvideo.net/en'}}}},{trackId:'ko-track',language:'ko',ttDownloadables:{'dfxp-ls-sdh':{downloadUrls:{1:'https://a.nflxvideo.net/ko'}}}}]}}))''')
    assert page.evaluate('fetchRequests.length')==0
    page.evaluate("window.postMessage({type:'PL_V3_CONTROL',enabled:true},'*')")
    page.wait_for_function("tracks.some(t=>t.source==='Netflix manifest'&&t.chosen&&t.cues[1].start===5&&t.cues[1].text==='다음 문장')")
    assert page.evaluate('fetchRequests')==['https://a.nflxvideo.net/ko']
    print('PASS: pre-activation manifest capture, selected-language CDN fetch, future TTML ticks parsed')
    page.close()
    page=browser.new_page(viewport={'width':1000,'height':600})
    page.set_content('''<html><body style="margin:0"><main style="position:relative;width:800px;height:450px;margin:20px auto"><video style="width:800px;height:450px"></video><div class="player-timedtext-text-container" style="position:absolute;bottom:40px;left:55%;width:max-content;white-space:nowrap;font:20px sans-serif"><span>안녕</span></div></main><article><p>Example page.</p></article></body></html>''')
    page.evaluate('''()=>{window.calls=[];window.preference=false;window.pauseCalls=0;window.chrome={runtime:{onMessage:{addListener:f=>window.handler=f},sendMessage:async m=>{if(m.type==='prefs')return {toolbarEnabled:preference,subtitleEngine:'google-free'};if(m.type==='toolbarPreference'){preference=m.enabled;return {ok:true}};if(m.type==='subtitleNetworkCandidates')return {resources:[]};return {ok:true}},connect:()=>{let msg,dis,closed=false;return {onMessage:{addListener:f=>msg=f},onDisconnect:{addListener:f=>dis=f},disconnect(){if(closed)return;closed=true;dis?.()},postMessage(m){calls.push(m);setTimeout(()=>{if(!closed){m.items.forEach((t,i)=>msg({index:i,text:'這是一段比較長的繁體中文翻譯'}));msg({done:true});}},80)}}}}};const v=document.querySelector('video');Object.defineProperty(v,'paused',{get:()=>false});v.pause=()=>{pauseCalls++};window.cmd=(command,extra={})=>{let response;handler({type:'command',command,...extra},{},x=>response=x);return response};}''')
    page.add_script_tag(content=(ROOT/'extension/content.js').read_text().replace('const host=location.hostname;',"const host='www.netflix.com';").replace(',location.origin)',',"*")'))
    page.evaluate("cmd('subMode',{mode:'bilingual'})")
    page.wait_for_function("document.querySelector('.player-timedtext-text-container').textContent.includes('繁體中文')")
    assert page.evaluate('pauseCalls')==0
    assert page.evaluate("calls[0].priority==='live'")
    center=page.evaluate('''()=>{let r=document.querySelector('.player-timedtext-text-container').getBoundingClientRect(),v=document.querySelector('video').getBoundingClientRect();return Math.abs(r.left+r.width/2-v.left-v.width/2)}''')
    assert center<1,center
    assert page.locator('[data-substatus]').count()==0
    assert page.evaluate("cmd('state').subDiagnostics.lastLatency>0")
    print('PASS: live cue renders during playback without pause; native root centered within 1 px; no automatic panel')
    page.evaluate("cmd('toolbar')")
    page.wait_for_function('preference===true')
    page.locator('button[title="隱藏浮動工具列"]').click()
    page.wait_for_function('preference===false')
    page.evaluate("cmd('subMode',{mode:'translated'});cmd('page',{mode:'bilingual',scope:'smart'})")
    page.wait_for_timeout(250)
    assert page.locator('[data-substatus],[data-pl-page-progress]').count()==0
    assert page.evaluate("cmd('state').toolbarEnabled===false")
    print('PASS: closed toolbar and progress panel stay hidden through later translation actions')
    page.evaluate("cmd('stopSub')")
    assert page.locator('.player-timedtext-text-container').inner_text()=='안녕'
    assert page.evaluate("document.querySelector('.player-timedtext-text-container').style.left==='55%'")
    assert page.evaluate("document.querySelector('.player-timedtext-text-container').style.transform==='' ")
    print('PASS: stop restores original text and native positioning')
    browser.close()
