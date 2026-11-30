const status=document.querySelector('#status'),target=document.querySelector('#target');
let state={pageMode:'original',subMode:'original'},tabId;
const engineSelects=['pageEngine','subtitleEngine'];
const engineNames={'gpt':'ChatGPT GPT','google-free':'Google 免費翻譯','chrome-local':'Chrome 本機翻譯'};
async function inject(){const [tab]=await chrome.tabs.query({active:true,currentWindow:true});if(!tab?.id)throw Error('找不到目前分頁');tabId=tab.id;await chrome.scripting.executeScript({target:{tabId},files:['content.js']});}
async function command(command,extra={}){await inject();const result=await chrome.tabs.sendMessage(tabId,{type:'command',command,...extra});if(!result||result.error)throw Error(result?.error||'指令未收到回應');return result;}
function paint(){for(const group of document.querySelectorAll('.seg'))for(const b of group.querySelectorAll('button'))b.setAttribute('aria-pressed',String(state[group.dataset.kind==='page'?'pageMode':'subMode']===b.dataset.mode));}
function localVisibility(s){s=s||{};document.querySelector('#localSetup').hidden=!engineSelects.some(k=>(s[k]||'gpt')==='chrome-local');}
async function refresh(strict=false,passive=false){try{state=passive&&tabId?await chrome.tabs.sendMessage(tabId,{type:'command',command:'state'}):await command('state');if(!state||state.error)throw Error(state?.error||'無狀態');paint();document.querySelector('#subFallback').checked=state.subFallback!==false;const d=state.subDiagnostics||{};document.querySelector('#subDiagnostics').textContent=`字幕軌 ${d.tracks||0}；讀取 ${d.cues||0} 句；來源 ${d.source||'未選定'}；最近即時翻譯 ${d.lastLatency||0} ms；${d.bridge||''}；前方已備 ${d.readyCount||0} 句；快取 DOM 更新 p95 ${d.syncP95??'未測'} ms（${d.syncSamples||0} 次，非畫面同步誤差）`;document.querySelector('#subState').textContent=state.subEnabled?(state.subError?'錯誤：'+state.subError:state.subStatus||'字幕翻譯已啟用'):(state.subStatus||'字幕待命');}catch(e){if(strict)throw e;}}
async function updateStatus(s){
  s=s||await chrome.storage.local.get({pageEngine:'gpt',subtitleEngine:'gpt'});
  const engines=engineSelects.map(k=>s[k]||'gpt'),usesGPT=engines.includes('gpt'),usesGoogle=engines.includes('google-free'),onlyLocal=engines.every(x=>x==='chrome-local');
  if(onlyLocal){status.textContent='網頁與字幕使用 Chrome 本機翻譯，不需要 ChatGPT 授權或本機服務。圖片／漫畫 OCR 仍需要啟動本機服務並登入 GPT。';return;}
  const r=await chrome.runtime.sendMessage({type:'status'}).catch(e=>({error:e.message}));
  if(r.error){status.textContent=`目前引擎：${engines.map(x=>engineNames[x]).join('、')}。${usesGoogle?'Google 免費翻譯需要啟動本機 Node 服務。':''}${usesGPT?'GPT 與圖片翻譯需要本機服務及符合資格的 ChatGPT 授權。':''}`;return;}
  let details='本機服務已連線';
  if(usesGPT)details+=r.sharing?' · ChatGPT 已授權':` · ChatGPT 尚未授權${r.email?'（'+r.email+'）':''}`;
  if(usesGoogle)details+=' · Google 免費翻譯已選取（可能限流）';
  if(engines.includes('chrome-local'))details+=' · Chrome 本機翻譯可用（需先準備語言模型）';
  status.textContent=details;
}
async function load(){const s=await chrome.storage.local.get({target:'zh-TW',pageEngine:'gpt',subtitleEngine:'gpt',localSource:'en',toolbarEnabled:false});document.querySelector('#toolbarEnabled').checked=s.toolbarEnabled;target.value=s.target;for(const key of engineSelects)document.querySelector('#'+key).value=s[key];const source=s.localSource==='zh-Hans'?'zh':s.localSource;const sourceSelect=document.querySelector('#localSource');sourceSelect.value=[...sourceSelect.options].some(o=>o.value===source)?source:'en';if(sourceSelect.value!==s.localSource)await chrome.storage.local.set({localSource:sourceSelect.value});localVisibility(s);await updateStatus(s);paint();refresh();}
async function resetCurrentPage(){try{await command('clear');}catch{}}
for(const key of engineSelects)document.querySelector('#'+key).onchange=async e=>{const value=e.target.value;await chrome.storage.local.set({[key]:value});const s=await chrome.storage.local.get(engineSelects);localVisibility(s);await resetCurrentPage();await updateStatus(s);status.textContent+='；已切換引擎，請重新啟動翻譯。';};
document.querySelector('#localSource').onchange=async e=>{await chrome.storage.local.set({localSource:e.target.value});await resetCurrentPage();status.textContent='已變更本機翻譯原文語言；請重新準備語言模型。';};
document.querySelector('#subFallback').onchange=async e=>{try{await command('subFallback',{enabled:e.target.checked});await refresh();}catch(err){status.textContent=err.message;}};
target.onchange=async()=>{await chrome.storage.local.set({target:target.value});await resetCurrentPage();await refresh();status.textContent='已切換目標語言；如使用 Chrome 本機翻譯，請重新準備語言模型。';};
document.querySelector('#settings').onclick=()=>chrome.runtime.openOptionsPage();
for(const b of document.querySelectorAll('button[data-mode],button[data-cmd]'))b.onclick=async()=>{b.disabled=true;try{if(b.dataset.mode){const kind=b.closest('.seg').dataset.kind;await command(kind==='page'?'pageMode':'subMode',{mode:b.dataset.mode});await refresh();}else{if(b.dataset.cmd==='image'&&!confirm('圖片辨識會將框選區域傳送給 OpenAI，可能消耗 ChatGPT 訂閱額度或額外點數。繼續？'))return;await command(b.dataset.cmd,{scope:b.dataset.scope,mode:state.pageMode==='original'?'bilingual':state.pageMode});await refresh(b.dataset.cmd==='stopSub');if(b.dataset.cmd==='stopSub')status.textContent=state.subEnabled?'停止未確認，請重新整理頁面':'已停止字幕翻譯，已還原原生字幕';if(['selection','image','prepareLocal'].includes(b.dataset.cmd))window.close();}}catch(e){status.textContent=e.message;}finally{b.disabled=false;}};
document.querySelector('#toolbarEnabled').onchange=async e=>{await chrome.storage.local.set({toolbarEnabled:e.target.checked});try{await command('toolbarPreference',{enabled:e.target.checked});}catch(err){status.textContent=err.message;}};
chrome.storage.onChanged.addListener((c,a)=>{if(a==='local'&&c.toolbarEnabled)document.querySelector('#toolbarEnabled').checked=c.toolbarEnabled.newValue===true;});
setInterval(()=>{if(tabId)refresh(false,true);},1000);
load();
