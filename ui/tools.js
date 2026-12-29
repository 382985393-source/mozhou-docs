'use strict';
const cn=()=>lang==='zh';
for(const close of document.querySelectorAll('.dismiss'))close.onclick=()=>close.closest('dialog').close();
$('folderBtn').onclick=$('moreFolder').onclick=()=>$('folderFiles').click();
$('folderFiles').onchange=async e=>{
 const list=Array.from(e.target.files);e.target.value='';
 try{
  if(!info)await connect();
  const supported=list.filter(f=>info.formats.includes(f.name.split('.').pop().toLowerCase())&&!f.name.startsWith('~$'));
  if(!supported.length)return msg(t('format'));
  if(supported.length<list.length)msg(t('folderPartial'));
  await add(supported)
 }catch{msg(t('offline'))}
};
$('linkBtn').onclick=$('moreUrl').onclick=()=>{
 $('linkError').textContent='';$('url').value='';$('linkDialog').showModal()
};
$('linkForm').onsubmit=async e=>{
 e.preventDefault();if(queue.length>=20)return msg(t('limit'));
 const url=$('url').value.trim();$('getUrl').disabled=true;$('linkError').textContent=t('work');
 try{
  const target=new URL(url);
  if(target.protocol!=='https:')throw new Error('address');
  const doc=await send('link',JSON.stringify({url,lang}));
  if(!$('linkDialog').open||queue.length>=20||$('url').value.trim()!==url)return;
  const file=new File([doc.text],target.hostname+'.md',{type:'text/markdown'});
  const item={name:findName(file.name),file,state:'done',ext:'md',text:doc.text,original:doc.text,notes:doc.notes};
  queue.push(item);current=item;mode='preview';redraw();$('linkDialog').close()
 }catch(e){$('linkError').textContent=t(e.message)}finally{$('getUrl').disabled=false}
};
const images=['png','jpg','jpeg','bmp','webp','gif'];
const recordings=['wav','mp3','m4a','flac','ogg','opus','wma','aiff'];
let outputs=[],sending=false,interrupted=false;
function selected(){
 const task=$('task').value,list=$('scope').value==='batch'?ready():[current].filter(Boolean);
 return list.filter(it=>task==='vision'?images.includes(it.ext):task==='transcribe'?recordings.includes(it.ext):true)
}
function describe(){
 const task=$('task').value;const n=selected().length;
 $('custom').hidden=task!=='custom';
 const what=task==='vision'?(cn()?'张图片':'images'):task==='transcribe'?(cn()?'份原始音频':'audio files'):(cn()?'份当前文本':'documents as text');
 let host;
 try{host=new URL($('base').value).host}catch{host=cn()?'所填服务':'your service'}
 $('scopeNote').textContent=cn()?'将发送 '+n+' '+what+' 至 '+host+'，可能收费。':'Send '+n+' '+what+' to '+host+'. Charges may apply.';
 $('ask').disabled=!n||sending
}
function openAssistant(config){
 $('setup').open=config||!$('base').value||!$('model').value;
 $('promptPanel').hidden=config;$('aiError').textContent='';
 $('scope').value='one';$('progress').textContent='';
 $('results').replaceChildren();$('output').hidden=true;outputs=[];
 const opts=['summary','todos','zh','en','clean','custom'];
 if(ready().some(i=>images.includes(i.ext)))opts.push('vision');
 if(ready().some(i=>recordings.includes(i.ext)))opts.push('transcribe');
 $('task').replaceChildren(...opts.map(k=>new Option(t(k),k)));
 if(current&&recordings.includes(current.ext))$('task').value='transcribe';
 if(current&&images.includes(current.ext))$('task').value='vision';
 describe();$('assistant').showModal()
}
$('settings').onclick=()=>openAssistant(true);
$('ai').onclick=()=>openAssistant(false);
$('task').onchange=$('scope').onchange=$('base').oninput=describe;
$('remember').onclick=()=>{
 if(!$('base').value.trim()||!$('model').value.trim())return $('aiError').textContent=t('config');
 $('aiError').textContent='';
 if($('promptPanel').hidden)$('assistant').close();else $('setup').open=false
};
$('forget').onclick=()=>{
 for(const id of ['base','model','secret','custom','answer'])$(id).value='';
 outputs=[];$('assistant').close()
};
function toBase64(file){
 return new Promise((resolve,reject)=>{
  const reader=new FileReader();reader.onerror=()=>reject(new Error('invalid'));
  reader.onload=()=>resolve(reader.result.split(',')[1]);reader.readAsDataURL(file)
 })
}
async function media(it,task){
 if(task==='transcribe')return toBase64(it.file);
 const bmp=await createImageBitmap(it.file);
 try{
  const ratio=Math.min(1,2048/Math.max(bmp.width,bmp.height)),canvas=el('canvas');
  canvas.width=Math.max(1,Math.round(bmp.width*ratio));canvas.height=Math.max(1,Math.round(bmp.height*ratio));
  const ctx=canvas.getContext('2d');ctx.fillStyle='white';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(bmp,0,0,canvas.width,canvas.height);
  return canvas.toDataURL('image/jpeg',.92).split(',')[1]
 }finally{bmp.close()}
}
function resultSelected(){
 const r=outputs[$('results').selectedIndex];if(!r)return;
 $('answer').value=r.text;$('apply').disabled=!!r.applied
}
$('ask').onclick=async()=>{
 if(sending)return;
 const task=$('task').value,list=selected();
 const params={lang,task,custom:task==='custom'?$('custom').value.trim():'',base:$('base').value.trim(),model:$('model').value.trim(),key:$('secret').value.trim()};
 if(!params.base||!params.model||(task==='custom'&&!params.custom)){
  $('setup').open=true;$('aiError').textContent=t('config');return
 }
 outputs=[];sending=true;interrupted=false;$('answer').value='';$('aiError').textContent='';$('results').replaceChildren();
 $('stop').hidden=false;$('output').hidden=true;
 const controls=[...document.querySelectorAll('#assistant input,#assistant button:not(#stop),#assistant select,#custom')];
 controls.forEach(b=>b.disabled=true);
 let failures=[];
 try{
  for(let i=0;i<list.length&&!interrupted;i++){
   const it=list[i];$('progress').textContent=(i+1)+' / '+list.length;
   try{
    const payload={...params};
    if(['vision','transcribe'].includes(task)){payload.blob=await media(it,task);payload.ext=it.ext}
    else{if(rawSize(it.text)>260000)throw new Error('aiLimit');payload.text=it.text}
    const doc=await send('assist',JSON.stringify(payload));
    const name=it.name.slice(0,-3)+'-'+task+'.md';
    outputs.push({it,name,text:doc.text});
    $('results').append(new Option(name,String(outputs.length-1)))
   }catch(err){
    failures.push(it.name+' · '+t(err.message));
    if(['rate','access','config','address','offline','service','timeout'].includes(err.message))break
   }
  }
 }finally{
  sending=false;controls.forEach(b=>b.disabled=false);
  $('stop').hidden=true;$('output').hidden=!outputs.length;$('aiError').textContent=failures.join('\n');
  $('progress').textContent=outputs.length+' / '+list.length+' '+t('ready');resultSelected();describe()
 }
};
$('stop').onclick=()=>{interrupted=true;$('stop').hidden=true};
$('assistant').oncancel=e=>{if(sending)e.preventDefault()};
$('assistant').onclose=()=>{outputs=[];$('answer').value='';$('results').replaceChildren()};
$('results').onchange=resultSelected;
$('answer').oninput=()=>{outputs[$('results').selectedIndex].text=$('answer').value};
$('apply').onclick=()=>{
 const r=outputs[$('results').selectedIndex];if(!r||r.applied||!r.text.trim())return;
 const combined=r.it.text.trimEnd()+'\n\n---\n\n'+r.text;
 if(rawSize(combined)>2097152){$('aiError').textContent=t('textLimit');return}
 r.it.text=combined;r.applied=true;$('apply').disabled=true;current=r.it;mode='source';redraw();$('progress').textContent=t('added')
};
$('saveAnswer').onclick=async()=>{
 if(outputs.length===1)return download(outputs[0].name,markdown(outputs[0].text));
 try{
  const data=outputs.map(({name,text})=>({name,text}));
  download('AI-Markdown.zip',await send('bundle',JSON.stringify(data)))
 }catch(e){$('aiError').textContent=t(e.message)}
};
