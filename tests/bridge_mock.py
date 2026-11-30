"""Page-world subtitle adapters with mocked fetch; no site navigation or live service."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    for site in ['youtube','netflix']:
        page=browser.new_page();page.set_content('<div id="movie_player"></div>')
        page.evaluate('''site=>{window.tracks=[];window.addEventListener('message',e=>{if(e.data?.type==='PL_V3_TRACK')tracks.push(e.data)});window.fetch=async u=>{const raw=site==='youtube'?JSON.stringify({events:[{tStartMs:1000,dDurationMs:2000,segs:[{utf8:'Hello'}]},{tStartMs:5000,dDurationMs:3000,segs:[{utf8:'Future'}]}]}):'<tt xmlns="http://www.w3.org/ns/ttml"><body><div><p begin="00:00:01.000" end="00:00:03.000">Hello</p><p begin="00:00:05.000" end="00:00:08.000"><span>Fu</span><span>ture</span></p></div></body></tt>';const r=new Response(raw,{headers:{'content-type':site==='youtube'?'application/json':'application/octet-stream'}});Object.defineProperty(r,'url',{value:String(u)});return r;};}''',site)
        if site=='youtube':page.evaluate("""()=>{const p=document.getElementById('movie_player');p.getOption=()=>({languageCode:'en'});p.getPlayerResponse=()=>({videoDetails:{videoId:'mock'},captions:{playerCaptionsTracklistRenderer:{captionTracks:[{languageCode:'en',vssId:'.en',baseUrl:'https://www.youtube.com/api/timedtext?lang=en'}]}}});}""")
        js=(ROOT/'extension/subtitle-bridge.js').read_text().replace('const host=location.hostname;',f"const host='www.{site}.com';").replace('u.origin!==location.origin','u.origin!==\'https://www.youtube.com\'').replace('window.postMessage(data,location.origin)','window.postMessage(data,"*")')
        page.add_script_tag(content=js)
        if site=='netflix':
            page.evaluate("fetch('https://oca.example.nflxvideo.net/opaque123')");page.wait_for_timeout(150);assert page.evaluate('tracks.length')==0
        page.evaluate("window.postMessage({type:'PL_V3_CONTROL',enabled:true},'*')")
        page.wait_for_function("tracks.some(t=>t.cues.length===2&&t.cues[1].start===5&&t.cues[1].text==='Future')",timeout=4000)
        print('PASS: '+site+' timed subtitle adapter (mock response)');page.close()
    browser.close()
