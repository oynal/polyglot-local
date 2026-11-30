from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=b.new_page();page.set_content('<html><body></body></html>')
    page.evaluate('''()=>{document.body.innerHTML='<div id="movie_player"></div>';window.tracks=[];window.statuses=[];window.addEventListener('message',e=>{if(e.data?.type==='PL_V3_TRACK')tracks.push(e.data);if(e.data?.type==='PL_TRACK_STATUS')statuses.push(e.data.status)});const p=document.querySelector('#movie_player');p.getOption=()=>({languageCode:'en'});p.getPlayerResponse=()=>({videoDetails:{videoId:'example'},captions:{playerCaptionsTracklistRenderer:{captionTracks:[{languageCode:'en',vssId:'.en',baseUrl:'https://www.youtube.com/api/timedtext?v=example&lang=en'}]}}});window.fetch=async url=>{const r=new Response(String(url).includes('native=1')?'<timedtext><body><p t="1000" d="2000">Hello</p><p t="5000" d="2000">Future</p></body></timedtext>':'',{headers:{'content-type':'application/xml'}});Object.defineProperty(r,'url',{value:String(url)});return r;};}''')
    page.add_script_tag(content=(ROOT/'extension/subtitle-bridge.js').read_text().replace('const host=location.hostname;',"const host='www.youtube.com';").replace('u.origin!==location.origin',"u.origin!=='https://www.youtube.com'").replace(',location.origin)',',"*")'));page.evaluate("window.postMessage({type:'PL_V3_CONTROL',enabled:true},'*')")
    page.wait_for_function("statuses.some(s=>s.includes('內容為空'))")
    page.evaluate("fetch('https://www.youtube.com/api/timedtext?v=example&lang=en&native=1')")
    page.wait_for_function("tracks.some(t=>t.source==='播放器 Fetch'&&t.cues[1]?.text==='Future'&&t.cues[1]?.start===5)")
    print('PASS: empty metadata response reported; actual native SRV3 response parsed with future timestamps')
    page.evaluate('''()=>{document.body.insertAdjacentHTML('beforeend','<ytd-transcript-segment-renderer><div class="segment-timestamp">0:01</div><div class="segment-text">Hello</div></ytd-transcript-segment-renderer><ytd-transcript-segment-renderer><div class="segment-timestamp">0:10</div><div class="segment-text">Future panel</div></ytd-transcript-segment-renderer>')}''')
    page.wait_for_function("tracks.some(t=>t.source==='YouTube 原生逐字稿'&&t.cues[1]?.start===10)")
    print('PASS: user-opened YouTube transcript panel parsed ahead of playback')
    page.close()
    page=b.new_page();page.set_content('<html><body></body></html>')
    page.evaluate('''()=>{window.tracks=[];window.addEventListener('message',e=>{if(e.data?.type==='PL_V3_TRACK')tracks.push(e.data)});}''');page.add_script_tag(content=(ROOT/'extension/subtitle-bridge.js').read_text().replace('const host=location.hostname;',"const host='www.netflix.com';").replace(',location.origin)',',"*")'))
    page.evaluate("window.postMessage({type:'PL_V3_CONTROL',enabled:true},'*')")
    page.evaluate('''()=>window.postMessage({type:'PL_CAPTURE_BODY',route:location.href,url:'https://a.nflxvideo.net/subtitle',raw:'WEBVTT\\n\\n00:00:01.000 --> 00:00:03.000\\nHello\\n\\n00:00:20.000 --> 00:00:22.000\\nFuture'},'*')''')
    page.wait_for_function("tracks.some(t=>t.source==='DevTools 原生回應'&&t.cues[1]?.start===20)")
    print('PASS: DevTools raw WebVTT ingestion into normal timeline')
    page.close()
    b.close()
