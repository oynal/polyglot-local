const $=s=>document.querySelector(s);
let catalogue=[];
const groups=[
  {key:'page',model:'pageModel',effort:'pageReasoningEffort',fallback:['model']},
  {key:'subtitle',model:'subtitleModel',effort:'subtitleReasoningEffort',fallback:['pageModel','model']},
  {key:'image',model:'imageModel',effort:'imageReasoningEffort',fallback:['pageModel','model']},
];
const effortLabels={none:'None（不進行推理）',minimal:'Minimal（極低）',low:'Low（低）',medium:'Medium（中）',high:'High（高）',xhigh:'X-High（極高）'};
async function send(type,extra={}){const r=await chrome.runtime.sendMessage({type,...extra});if(r?.error)throw Error(r.error);return r;}
function say(t){$('#status').textContent=t;}
async function update(){let r;try{r=await send('status');}catch(e){say('本機服務尚未連線。若只使用 Chrome 本機翻譯，可忽略此訊息；使用 GPT 或 Google 免費翻譯時，請啟動 Node 服務並設定配對碼。');$('#accounts').replaceChildren(new Option('無法連線',''));return;}say((r.connected?`帳號：${r.email}\n${r.sharing?'已授權使用 ChatGPT 訂閱額度':'尚未授權使用 ChatGPT 額度'}`:'尚未登入 ChatGPT')+(r.authError?'\n'+r.authError:''));$('#accounts').replaceChildren(new Option('選擇帳號',''),...r.profiles.map(p=>new Option(`${p.email} · ${p.id.slice(-6)}`,p.id)));$('#accounts').value=r.active||'';}
async function wrap(fn){try{await fn();}catch(e){say(e.message);}}
function findModel(id){return catalogue.find(m=>m.id===id);}
function setEffortOptions(group,selected){
  const select=$('#'+group.effort),model=findModel($('#'+group.model).value),modelId=$('#'+group.model).value;
  if(!model){
    select.replaceChildren(new Option('模型預設（未取得模型能力）',''));
    if(selected)select.add(new Option(`${effortLabels[selected]||selected}（待確認支援）`,selected));
    select.value=selected||'';
    select.disabled=!modelId;
    return selected||'';
  }
  const supported=model.reasoningEfforts||[];
  select.replaceChildren(new Option('模型預設（不指定）',''),...supported.map(value=>new Option(effortLabels[value]||value,value)));
  const next=selected&&supported.includes(selected)?selected:(supported.includes('low')?'low':supported.includes('medium')?'medium':supported[0]||'');
  select.value=next;
  select.disabled=false;
  return next;
}
function modelOptionLabel(model,forImage=false){
  let label=model.name||model.id;
  if(forImage){if(model.supportsImage===true)label+='（支援圖片）';else if(model.supportsImage===false)label+='（不支援圖片）';else label+='（影像能力未確認）';}
  return label;
}
function populateModel(group,selected){
  const select=$('#'+group.model),image=group.key==='image';
  select.replaceChildren(new Option('請選擇模型',''));
  for(const model of catalogue){const option=new Option(modelOptionLabel(model,image),model.id);if(image&&model.supportsImage===false)option.disabled=true;select.add(option);}
  if(selected&&!catalogue.some(m=>m.id===selected)){select.add(new Option(`${selected}（目前清單未提供）`,selected));}
  select.value=selected||'';
}
async function migrateAndLoad(){
  const s=await chrome.storage.local.get({pair:'',model:'',pageModel:'',subtitleModel:'',imageModel:'',pageReasoningEffort:'',subtitleReasoningEffort:'',imageReasoningEffort:'',target:'zh-TW',toolbarEnabled:false});
  const pageModel=s.pageModel||s.model||'';
  const subtitleModel=s.subtitleModel||pageModel;
  const imageModel=s.imageModel||pageModel;
  await chrome.storage.local.set({pageModel,subtitleModel,imageModel});
  $('#pair').value=s.pair;
  for(const g of groups){
    const modelValue=g.key==='page'?pageModel:g.key==='subtitle'?subtitleModel:imageModel;
    populateModel(g,modelValue);
    if(catalogue.length){
      const effort=setEffortOptions(g,s[g.effort]);
      if(effort!==s[g.effort])await chrome.storage.local.set({[g.effort]:effort});
    }else{
      const select=$('#'+g.effort);
      select.replaceChildren(new Option('模型預設（尚未更新模型能力）',''));
      if(s[g.effort])select.add(new Option(`${effortLabels[s[g.effort]]||s[g.effort]}（待確認支援）`,s[g.effort]));
      select.value=s[g.effort]||'';
    }
  }
  await update();
}
$('#save').onclick=()=>wrap(async()=>{await chrome.storage.local.set({pair:$('#pair').value.trim()});await update();});
$('#refresh').onclick=()=>wrap(update);
$('#login').onclick=()=>wrap(async()=>{await send('login');say('請在新分頁完成官方授權，再回到此頁按重新整理狀態。');});
$('#add').onclick=()=>wrap(async()=>{await send('login',{add:true});say('請完成新帳號授權後重新整理。');});
$('#accounts').onchange=()=>wrap(async()=>{if(!$('#accounts').value)return;await send('select',{id:$('#accounts').value});await chrome.storage.local.set({model:'',pageModel:'',subtitleModel:'',imageModel:'',pageReasoningEffort:'',subtitleReasoningEffort:'',imageReasoningEffort:''});for(const g of groups){populateModel(g,'');setEffortOptions(g,'');}await update();});
$('#models').onclick=()=>wrap(async()=>{
  const r=await send('models');catalogue=r.models||[];
  const s=await chrome.storage.local.get({pageModel:'',subtitleModel:'',imageModel:'',model:'',pageReasoningEffort:'',subtitleReasoningEffort:'',imageReasoningEffort:''});
  const migrated={pageModel:s.pageModel||s.model||'',subtitleModel:s.subtitleModel||s.pageModel||s.model||'',imageModel:s.imageModel||s.pageModel||s.model||''};
  await chrome.storage.local.set(migrated);
  for(const g of groups){const id=migrated[g.key+'Model'];populateModel(g,id);const next=setEffortOptions(g,s[g.effort]);await chrome.storage.local.set({[g.effort]:next});}
  say(`已取得 ${catalogue.length} 個可用模型。三種工作已分別載入模型與推理強度選項。`);
});
for(const g of groups){
  $('#'+g.model).onchange=()=>wrap(async()=>{
    await chrome.storage.local.set({[g.model]:$('#'+g.model).value});
    const next=setEffortOptions(g,'');await chrome.storage.local.set({[g.effort]:next});
    say(`${g.key==='page'?'網頁':g.key==='subtitle'?'字幕':'圖片'}模型已更新。`);
  });
  $('#'+g.effort).onchange=()=>chrome.storage.local.set({[g.effort]:$('#'+g.effort).value});
}
$('#logout').onclick=()=>wrap(async()=>{const r=await send('logout');await update();if(!r.revoked)say('已清除本機登入。未確認遠端撤銷，請至 ChatGPT 設定解除連結。');});
$('#clearCache').onclick=()=>wrap(async()=>{await send('clearCache');say('已清除本機持久化翻譯快取；既有分頁記憶中的譯文需重新載入頁面清除。');});
wrap(migrateAndLoad);
