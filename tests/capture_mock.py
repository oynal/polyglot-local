from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page()
    page.set_content('<button id="start"></button><button id="stop"></button><pre id="status"></pre>')
    page.evaluate('''()=>{window.sent=[];window.reads=0;window.testRoute='https://www.netflix.com/watch/1';window.chrome={devtools:{inspectedWindow:{tabId:1,eval:(q,cb)=>cb(window.testRoute,null)},network:{onNavigated:{addListener:f=>window.nav=f},onRequestFinished:{addListener:f=>window.finish=f}}},tabs:{sendMessage:async(id,msg)=>{sent.push(msg);return {ok:true}}}};window.response=(url,mime,body)=>({request:{url},response:{status:200,content:{mimeType:mime,size:body.length},headers:[]},getContent:cb=>{reads++;cb(body,'')}})}''')
    page.add_script_tag(path=str(ROOT/'extension/capture.js'))
    page.evaluate("finish(response('https://a.nflxvideo.net/sub.vtt','text/vtt','WEBVTT\\n\\n00:00:01.000 --> 00:00:04.000\\nHello'))")
    assert page.evaluate('reads')==0
    page.click('#start');page.wait_for_function("document.querySelector('#start').disabled")
    page.evaluate("finish(response('https://a.nflxvideo.net/movie.mp4','video/mp4','binary'));finish(response('https://other.example/sub.vtt','text/vtt','WEBVTT'));finish(response('https://a.nflxvideo.net/sub.vtt?secret=NOT_EXPORTED','text/vtt','WEBVTT\\n\\n00:00:01.000 --> 00:00:04.000\\nHello'))")
    page.wait_for_function('sent.length===1');assert page.evaluate('reads')==1;assert page.evaluate("!sent[0].url.includes('secret')")
    page.click('#stop');page.evaluate("finish(response('https://a.nflxvideo.net/sub.vtt','text/vtt','WEBVTT'))");page.wait_for_timeout(50);assert page.evaluate('reads')==1
    print('PASS: DevTools opt-in, scoped subtitle-only capture, query redaction, stop prevents capture');b.close()
