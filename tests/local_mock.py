"""Verify local routing and model preparation without external inference."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content('<main><p id="line">Hello world</p></main>')
    page.evaluate('''()=>{window.remoteCalls=0;window.localCalls=0;window.Translator={availability:async()=> 'available',create:async()=>({translate:async(t)=>{localCalls++;return '本機：'+t},destroy(){}})};window.chrome={runtime:{onMessage:{addListener:f=>window.handler=f},sendMessage:async m=>({target:'zh-TW',localSource:'en',pageEngine:'chrome-local',subtitleEngine:'chrome-local'}),connect:()=>{remoteCalls++;throw Error('unexpected remote request')}}};window.cmd=(command,mode,scope)=>handler({type:'command',command,mode,scope},{},()=>{});}''')
    page.add_script_tag(path=str(root/'extension/content.js'))
    page.evaluate("cmd('prepareLocal')")
    page.get_by_role('button',name='準備本機翻譯').click()
    page.wait_for_function("document.documentElement.textContent.includes('Chrome 本機翻譯已準備完成')")
    page.evaluate("cmd('page','bilingual','smart')")
    page.wait_for_selector('#line .polyglot-translation')
    assert page.locator('#line').inner_text()=='Hello world\n本機：Hello world'
    assert page.evaluate('remoteCalls')==0
    assert page.evaluate('localCalls')==1
    page.evaluate("cmd('pageMode','original');cmd('pageMode','bilingual')")
    assert page.evaluate('localCalls')==1
    page.evaluate("cmd('clear')")
    assert page.locator('#line').inner_text()=='Hello world'
    print('PASS: Chrome local model preparation, no remote call, display switching and clearing (mock model)')
    browser.close()
