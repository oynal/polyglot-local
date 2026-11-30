"""Popup provider-selection smoke test. Run with Playwright + Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'extension/popup.html').read_text().replace('<script src="popup.js"></script>','')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content(html)
    page.evaluate('''()=>{
      window.store={target:'zh-TW',pageEngine:'google-free',subtitleEngine:'chrome-local',localSource:'zh-Hans',toolbarEnabled:false};
      window.chrome={
        storage:{
          local:{
            get:async defaults=>{if(Array.isArray(defaults)){const out={};for(const k of defaults)if(k in store)out[k]=store[k];return out;}return {...(defaults||{}),...store};},
            set:async values=>Object.assign(store,values)
          },
          onChanged:{addListener:()=>{}}
        },
        runtime:{
          sendMessage:async m=>m.type==='status'?{connected:true,sharing:false,email:'test@example.invalid'}:{ok:true},
          openOptionsPage:()=>{}
        },
        tabs:{
          query:async()=>[{id:1,windowId:1}],
          sendMessage:async(tabId,m)=>m.command==='state'?{pageMode:'original',subMode:'original',pageEnabled:false,subEnabled:false,subFallback:true,subDiagnostics:{}}:{ok:true}
        },
        scripting:{executeScript:async()=>{}}
      };
    }''')
    page.add_script_tag(path=str(ROOT/'extension/popup.js'))
    page.wait_for_function("document.querySelector('#pageEngine').value==='google-free' && document.querySelector('#subtitleEngine').value==='chrome-local'")
    assert page.locator('#localSetup').is_visible()
    assert page.locator('#localSource').input_value()=='zh'
    assert page.evaluate("store.localSource")=='zh'
    page.locator('#pageEngine').select_option('gpt')
    page.wait_for_function("store.pageEngine==='gpt'")
    assert page.locator('#localSetup').is_visible()
    print('PASS: independent page/subtitle engine settings, legacy zh-Hans migration, Chrome Local setup visibility')
    browser.close()
