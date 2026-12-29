'use strict';
const $=id=>document.getElementById(id);
const words={
 credit:['墨舟文档 · © 2026 Mozhou contributors · 社区许可 1.0','© 2026 Mozhou contributors · Community License 1.0'],
 pictures:['墨舟 + Office 图片识别','Mozhou + Office OCR'],mediaSkip:['部分图片未识别到文字或超过 30 张。','No text in some images or the 30-image limit was reached.'],
 engine:['转换引擎','Reader'],own:['墨舟 · 本机','Mozhou · Local'],compat:['MarkItDown · 本机','MarkItDown · Local'],notInstalled:['未安装扩展组件。','Optional component missing.'],
 settings:['AI 设置','AI setup'],ai:['AI 助手','AI tools'],folder:['文件夹','Folder'],link:['导入链接','Import URL'],
 linkLabel:['网页、文档或 YouTube 链接','Web, document or YouTube URL'],get:['联网读取','Fetch'],
 linkHint:['仅访问公开 HTTPS 链接。视频仅读取已有字幕。','Public HTTPS links only. Videos require existing captions.'],
 base:['服务地址（兼容 OpenAI 的基础地址）','Service base URL (OpenAI compatible)'],model:['模型名称','Model'],key:['API 密钥（本地服务可留空）','API key (optional locally)'],
 temp:['设置仅在本页有效。密钥不写入磁盘。','Settings last for this tab. The key is kept in memory.'],
 forget:['清除设置','Clear settings'],session:['本页使用','Use in tab'],
 task:['处理方式','Task'],scope:['范围','Scope'],one:['当前文件','Current file'],all:['全部已完成','All ready files'],
 ask:['确认发送','Confirm & send'],stop:['停止后续','Stop after this'],summary:['摘要','Summarize'],todos:['提取待办','Action items'],
 zh:['翻译成中文','To Chinese'],en:['翻译成英文','To English'],clean:['整理排版','Clean up'],custom:['自定义要求','Custom instructions'],vision:['图片描述与识别','Describe image'],transcribe:['音频转文字','Transcribe audio'],
 apply:['追加到此文档','Append to document'],resultSave:['下载结果','Download results'],added:['已追加到原文末尾','Appended to document'],
 address:['链接不可用。请使用公开 HTTPS 地址或本机 AI 地址。','Use public HTTPS or a local AI endpoint.'],
 config:['请填写服务地址、模型和处理要求。','Check the address, model and task.'],
 aiLimit:['单份文字上限 260 KB，或生成结果过长。请拆分后重试。','Split long inputs (260 KB max) or request a shorter answer.'],
 service:['服务未能完成请求，请核对网络和配置。','Request failed. Check your connection and settings.'],
 rate:['请求过于频繁，请稍后重试。','Too many requests. Try later.'],access:['访问被拒绝，请核对权限或密钥。','Access denied. Check permission or key.'],
 refusal:['请求未通过服务审核，请调整内容。','The request was declined. Review the content.'],
 reviewHidden:['此格式可能包含隐藏数据，分享前请复核。','Review for hidden data before sharing.'],
 partialArchive:['部分条目不支持、已加密或属于嵌套压缩包，已跳过。','Skipped unsupported, encrypted or nested entries.'],
 noOCR:['本机文字识别不可用，请检查系统语言包。','Local OCR unavailable. Check system language packs.'],
 noText:['未识别出图中文字，可用 AI 助手描述图片。','No words detected. AI can describe the image.'],
 audioLocal:['已读取音频信息。转文字请在 AI 助手中选择音频转文字。','Audio info only. Use Transcribe audio in AI tools.'],
 captions:['已提取已有字幕。','Existing captions extracted.'],captionsFail:['字幕不可用，请确认视频有公开字幕。','Captions unavailable. Check the video.'],
 speaker:['包含演讲备注，分享前请复核。','Includes speaker notes. Review before sharing.'],ocr:['已使用本机文字识别，请核对结果。','Local OCR used. Check the result.'],
 folderPartial:['已跳过不支持的文件。','Skipped unsupported files.'],
 brand:['墨舟文档','Mozhou Docs'],privacy:['默认本机处理','Local by default'],help:['使用说明','Help'],
 title:['文档转','Documents to'],subtitle:['保留标题、列表和表格，转换后可直接编辑。','Keep headings, lists and tables. Edit the result before saving.'],
 drop:['将文件拖到这里','Drop your files here'],limits:['一次最多 20 个文件，单个不超过 25 MB','Up to 20 files, 25 MB each'],select:['选择文件','Choose files'],sample:['试用示例','Try an example'],
 release:['松开添加文件','Drop to add files'],workspace:['转换工作台','Workspace'],merge:['合并下载','Merge into one'],zip:['打包下载','Save ZIP'],
 queue:['文件列表','Files'],clear:['清空','Clear all'],add:['添加文件','Add files'],copy:['复制','Copy'],download:['下载 .md','Save .md'],
 preview:['预览','Preview'],source:['编辑 Markdown','Edit Markdown'],revert:['还原','Revert'],remove:['移除','Remove'],up:['上移','Move up'],down:['下移','Move down'],
 wait:['等待转换','Queued'],work:['正在转换…','Converting…'],done:['已完成','Ready'],error:['失败','Failed'],edited:['已编辑','Edited'],chars:['个字符','characters'],
 unsaved:['编辑仅在本页保留','Edits stay in this tab'],format:['不支持该文件格式，请查看使用说明。','Unsupported format. Check Help for accepted file types.'],
 limit:['最多添加 20 个文件，请先移除一部分。','Remove files to stay within the 20-file limit.'],
 large:['文件超过 25 MB，请先拆分。','Split files larger than 25 MB before importing.'],
 invalid:['文件损坏或内容与格式不符，请重新导出原文件。','Invalid or damaged file. Export a fresh copy from the original app.'],
 empty:['没有可转换的文字或表格。','No readable text or tables found.'],
 locked:['文件已加密，请使用有权访问的未加密副本。','This document is encrypted. Use an authorized unencrypted copy.'],
 encoding:['无法识别文字编码，请另存为 UTF-8。','Unknown encoding. Save the text as UTF-8.'],
 complex:['文档过于复杂，请减少页数、表格列数或拆分后重试。','Too many pages, columns or elements. Split this document and retry.'],
 textLimit:['文本超过 2 MB，请拆分后重试。','Text exceeds 2 MB. Split this document and retry.'],
 scan:['未找到可提取的文字。扫描版 PDF 需要先做 OCR。','No extractable text. Scanned PDFs need OCR first.'],
 emptyPages:['已跳过没有文字层的页面。','Pages without text were skipped.'],
 hidden:['已跳过隐藏的工作表、行列或幻灯片。','Hidden sheets, rows, columns or slides were skipped.'],
 formula:['未缓存结果的公式保留为文本。','Formulas without cached values are shown as text.'],
 media:['仅提取文字和表格，不导出内嵌媒体。','Only text and tables were extracted. Embedded media is omitted.'],
 timeout:['转换超时，请拆分文件重试。','Conversion timed out. Split the file and retry.'],
 busy:['本机正在处理其他文件，请稍后重试。','The converter is busy. Try again shortly.'],
 offline:['本机服务未连接，请重新启动墨舟。','Local service unavailable. Open Mozhou again.'],
 blocked:['本机会话已更新，请保存编辑内容后刷新。','Local session changed. Save your edits and reload.'],
 filename:['文件名冲突，请更改文件名。','Conflicting file names. Please rename them.'],
 bundleLimit:['导出内容过大，请分批下载。','Export too large. Download smaller batches.'],
 previewLimit:['内容较长，已切换到编辑模式，仍可完整导出。','Large document. The editor shows the full export instead.'],
 copyOk:['已复制 Markdown','Markdown copied'],manual:['已选中文本，请按 Ctrl+C 或 ⌘C 复制。','Press Ctrl+C or ⌘C to copy the selection.'],
 retry:['重试','Retry'],yes:['确认','Confirm'],cancel:['取消','Cancel'],clearAsk:['清空文件列表','Clear the file list'],clearHint:['当前文档和编辑内容将从本页移除，原文件不受影响。','This removes the documents and edits from this tab. Original files are untouched.'],
 removeAsk:['移除文件','Remove file'],lose:['此文件的编辑内容将丢失。','Your edits to this file will be lost.'],
 revertAsk:['还原转换结果','Restore original conversion'],missing:['请重新启动本机应用。','Restart the local app.'],
 help1:['支持哪些格式？','Which file types are supported?'],help1p:['单文件最多 25 MB，文字和输出最多 2 MB。','25 MB per file. Text and output are limited to 2 MB.'],
 help2:['识别和联网','OCR and network access'],help2p:['图片和 PDF 前 30 页中的无文字页可用 Windows 语言包识别。导入链接需要联网。AI 仅在确认发送后调用，可能收费。','On Windows, installed language packs can recognize images and textless pages among the first 30 PDF pages. Links require network access. AI runs only after confirmation and may incur costs.'],
 help3:['怎么导出？','How do I save?'],help3p:['点击文件切换预览和编辑。用上移或下移调整合并顺序。批量下载只包含成功的文件。原文件不会被修改，关闭页面前请保存。','Select a file to preview or edit. Reorder it with the arrows before merging. Batch downloads include successful items only. Your originals stay intact. Save before closing the tab.'],
 partial:['只下载已转换的文件','Save successful files only'], ready:['完成','ready'], batch:['合并文档','Merged documents'], example:['春日市集计划','Spring market plan'],
 badPreview:['预览失败，请切换至编辑模式。','Preview unavailable. Switch to the editor.']
};
const paths={
 spark:'M10 3q0 9-8 9 8 0 8 9 0-9 8-9-8 0-8-9M18 2v6m-3-3h6',
 stack:'M3 5h6l3 3h9v12H3ZM5 2h6l3 3h5',link:'M10 14l4-4M7 10l-2 2a5 5 0 0 0 7 7l2-2m-4-10 2-2a5 5 0 0 1 7 7l-2 2',
 lock:'M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3M12 14v3',
 globe:'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M3 12h18m-9-9q-8 9 0 18 8-9 0-18',
 help:'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M9.5 9a2.6 2.6 0 1 1 4 2.2Q12 12 12 14m0 3h.01',
 folder:'M3 9V6q0-2 2-2h5l2 3h7q2 0 2 2v1M4 20h14q1 0 1.6-1l2-7.5H6L3.6 19Q3 20 3 18V9',
 sheet:'M5 3h10l4 4v14H5zM14 3v5h5M9 12h6m-6 4h5',
 merge:'M12 3v12M8 7l4-4 4 4M4 21v-4q0-4 4-4h8q4 0 4 4v4',
 archive:'M4 3h16v5H4zM5 8v13h14V8m-9 4h4',plus:'M5 12h14M12 5v14',note:'M5 3h10l4 4v14H5zM8 16v-5l2.8 3.2 2.7-3.2v5m2-3.5v4',
 copy:'M8 8h12v13H8zM4 15V3h11',download:'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
 eye:'M2 12q10-15 20 0-10 15-20 0M9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
 code:'m8 7-5 5 5 5m8-10 5 5-5 5M14 4l-4 16',undo:'M4 5v6h6m-6 0 4-4a7 7 0 1 1-1 11',x:'M6 6l12 12M6 18 18 6',
 up:'m6 15 6-6 6 6',down:'m6 9 6 6 6-6',check:'m4 12 5 5L20 6'
};
const svg=k=>'<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[k]+'"/></svg>';
document.querySelectorAll('[data-icon]').forEach(e=>e.outerHTML=svg(e.dataset.icon));
let lang='zh';
try{lang=localStorage.getItem('mozhou-lang')|| (navigator.language.toLowerCase().startsWith('zh')?'zh':'en')}catch{}
if(!['zh','en'].includes(lang))lang='zh';
const t=k=>(words[k]||words.invalid)[lang==='zh'?0:1];
let queue=[],current=null,running=false,mode='preview',info,renderId=0,notifyId,dragDepth=0;
const rawSize=s=>new Blob([s]).size;
const size=bytes=>bytes<1024?bytes+' B':bytes<1048576?(bytes/1024).toFixed(1)+' KB':(bytes/1048576).toFixed(1)+' MB';
function el(tag,cls,text){
 const node=document.createElement(tag);if(cls)node.className=cls;if(text!=null)node.textContent=text;return node;
}
function msg(s){
 $('toast').textContent=s;$('toast').hidden=false;clearTimeout(notifyId);notifyId=setTimeout(()=>$('toast').hidden=true,4500);
}
function iconButton(icon,key,fn){
 const btn=el('button','small');btn.innerHTML=svg(icon);btn.title=t(key);btn.setAttribute('aria-label',t(key));btn.onclick=fn;return btn;
}
function modal(title,lines,yes){
 $('dtitle').textContent=t(title);$('desc').replaceChildren();$('decide').replaceChildren();
 for(const [head,body] of lines){if(head)$('desc').append(el('h3','',head));$('desc').append(el('p','',body))}
 if(yes){
  const no=el('button','outline',t('cancel'));no.onclick=()=>$('dialog').close();
  const ok=el('button','primary',t('yes'));ok.onclick=()=>{$('dialog').close();yes()};
  $('decide').append(no,ok);
 }
 $('dialog').showModal();
}
function localize(){
 document.documentElement.lang=lang==='zh'?'zh-CN':'en';document.title=t('brand');
 $('brand').textContent=t('brand');$('langName').textContent=lang==='zh'?'EN':'中文';
 document.querySelectorAll('[data-t]').forEach(n=>n.textContent=t(n.dataset.t));
 $('types').replaceChildren();
 for(const name of ['PDF','Word','Excel','PowerPoint','EPUB','ZIP','HTML','PNG','MP3','MSG']){
  const item=el('span','type');const badge=el('b','doc '+name.toLowerCase(),name==='PowerPoint'?'P':name==='Word'?'W':name==='Excel'?'X':name==='HTML'?'</>':name==='JSON'?'{}':name);
  item.append(badge,document.createTextNode(name));$('types').append(item)
 }
 redraw();
}
async function connect(){
 const r=await fetch('/api/info',{cache:'no-store'});if(!r.ok)throw new Error('offline');
 const v=await r.json();if(v.app!=='mozhou-docs')throw new Error('offline');
 info=v;$('files').accept=v.formats.map(f=>'.'+f).join(',');
 $('compat').hidden=!v.second?.length;$('engineBox').hidden=false;
}
async function send(path,body,extra={}){
 try{
  if(!info)await connect();
  const r=await fetch('/api/'+path,{method:'POST',headers:{'X-Mozhou':info.nonce,...extra},body});
  if(!r.ok)throw new Error((await r.json()).error);
  return path==='bundle'?await r.blob():await r.json()
 }catch(e){throw new Error(Object.hasOwn(words,e.message)?e.message:'offline')}
}
function findName(name){
 let stem=Array.from(name.replace(/\.[^.]*$/,'').replace(/[\\/:*?"<>|\x00-\x1f]/g,'-').trim().replace(/^\.+/,'')).slice(0,58).join('')||'document';
 if(/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(stem))stem='_'+stem;
 let out=stem+'.md',n=2;while(queue.some(it=>it.name.toLowerCase()===out.toLowerCase()))out=stem+'-'+(n++)+'.md';
 return out
}
async function add(files){
 if(!files.length)return;
 let first=null;
 for(const file of files){
  if(queue.length>=20){msg(t('limit'));break}
  const ext=(file.name.match(/\.([a-z0-9]+)$/i)?.[1]||'').toLowerCase();
  const engine=$('engine').value;
  const item={file,ext,engine,name:findName(file.name),state:'wait',text:'',original:'',notes:[]};
  if(!first)first=item;queue.push(item)
 }
 if(first){current=first;mode='preview';redraw();await processQueue()}
}
async function processQueue(){
 if(running)return;running=true;
 try{
  let item;
  while((item=queue.find(it=>it.state==='wait'))){
   item.state='work';drawList();if(item===current)show();
   try{
    if(!info)await connect();
    if(!info.formats.includes(item.ext))throw new Error('format');
    if(item.file.size>info.max)throw new Error('large');
    const engine=item.engine==='compat'&&info.second.includes(item.ext)?'compat':
     item.engine==='pictures'&&['pptx','docx','xlsx'].includes(item.ext)?'pictures':'local';
    const data=await send('convert',item.file,{'X-Format':item.ext,'X-Language':lang,'X-Engine':engine});
    item.actual=engine;
    item.original=item.text=data.text;item.notes=data.notes;item.state='done'
   }catch(e){item.state='error';item.reason=e.message}
   drawList();if(item===current)show()
  }
 }finally{running=false}
}
function remove(item){
 function discard(){
  const index=queue.indexOf(item);if(index<0)return;queue.splice(index,1);
  if(current===item){current=queue[Math.min(index,queue.length-1)]||null;mode='preview'}
  redraw()
 }
 if(item.text!==item.original)modal('removeAsk',[[null,t('lose')]],discard);else discard()
}
function move(item,direction){
 const i=queue.indexOf(item),j=i+direction;if(i<0||j<0||j>=queue.length)return;
 [queue[i],queue[j]]=[queue[j],queue[i]];drawList()
}
function drawList(){
 const total=queue.length,done=ready().length,queued=queue.some(it=>['wait','work'].includes(it.state));
 $('welcome').hidden=!!total;$('workspace').hidden=!total;
 $('stats').textContent=done+' / '+total+' '+t('ready');$('pack').disabled=$('merge').disabled=!done||queued;
 for(const id of ['more','moreFolder','moreUrl'])$(id).disabled=total>=20;$('items').replaceChildren();
 queue.forEach((item,i)=>{
  const row=el('div','row'+(item===current?' selected':''));const btn=el('button','pick');
  const badge=el('b','doc '+(item.ext==='docx'?'word':item.ext==='pptx'?'powerpoint':item.ext==='xlsx'?'excel':'')+' '+item.ext,item.ext.slice(0,4).toUpperCase()||'?');
  const text=el('span','fileInfo');const title=el('strong','',item.file.name);title.title=item.file.name;
  text.append(title,el('span',item.state,size(item.file.size)+' · '+(item.text!==item.original?t('edited'):t(item.state))));
  btn.append(badge,text);btn.onclick=()=>{current=item;mode='preview';redraw()};
  const actions=el('div','fileActions');
  if(queue.length>1){
   const up=iconButton('up','up',()=>move(item,-1)),down=iconButton('down','down',()=>move(item,1));up.disabled=i===0;down.disabled=i===queue.length-1;actions.append(up,down)
  }
  actions.append(iconButton('x','remove',()=>remove(item)));row.append(btn,actions);$('items').append(row)
 });
}
function metrics(){
 const count=current?.state==='done'?Array.from(current.text).length:0;
 $('counts').textContent=current?.state==='done'?count.toLocaleString()+' '+t('chars')+'  ·  '+size(rawSize(current.text))+' · '+t(current.actual==='compat'?'compat':current.actual==='pictures'?'pictures':'own'):'';
 const dirty=current&&current.text!==current.original;
 $('dirty').textContent=dirty?t('unsaved'):'';$('undo').hidden=!dirty
}
async function show(){
 const active=++renderId,it=current;
 if(!it){$('editor').value='';$('paper').replaceChildren();$('status').replaceChildren();$('fileName').textContent='';return}
 const done=it.state==='done';
 $('fileName').textContent=done?it.name:it.file.name;$('fileName').title=$('fileName').textContent;
 for(const id of ['preview','source','copy','download','ai'])$(id).disabled=!done;
 const notices=it.notes.map(t);
 if(done&&rawSize(it.text)>info.preview){mode='source';notices.push(t('previewLimit'));$('preview').disabled=true}
 $('note').textContent=notices.join(' ');$('note').hidden=!notices.length;
 for(const k of ['preview','source'])$(k).setAttribute('aria-pressed',String(k===mode));
 $('paper').hidden=$('editor').hidden=$('status').hidden=true;metrics();
 $('paper').replaceChildren();$('status').replaceChildren();
 if(!done){
  $('status').hidden=false;
  $('status').append(el('p',it.state,t(it.reason||it.state)));
  if(it.state==='error'&&['busy','offline','timeout'].includes(it.reason)){
   const retry=el('button','outline',t('retry'));retry.onclick=()=>{info=null;it.state='wait';it.reason='';processQueue()};$('status').append(retry)
  }
  return
 }
 if(mode==='source'){$('editor').value=it.text;$('editor').hidden=false;return}
 $('paper').hidden=false;$('paper').scrollTop=0;
 if(!it.text)return;
 try{
  const rendered=await send('preview',it.text);
  if(active===renderId)$('paper').innerHTML=rendered.html
 }catch(e){if(active===renderId)$('paper').textContent=t(e.message)||t('badPreview')}
}
function redraw(){drawList();show()}


function download(name,blob){
 const href=URL.createObjectURL(blob);const a=document.createElement('a');a.href=href;a.download=name;document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(href),60000)
}
const ready=()=>queue.filter(it=>it.state==='done');
const markdown=text=>new Blob([text],{type:'text/markdown;charset=utf-8'});
function batch(zip){
 const list=ready();
 async function save(){
  try{
   if(zip){
    const data=list.map(it=>({text:it.text,name:it.name}));
    const body=JSON.stringify(data);if(rawSize(body)>32*1024*1024)throw new Error('bundleLimit');
    download('Mozhou-Markdown.zip',await send('bundle',body));
   }else{
    const parts=list.map(it=>'# '+it.name.slice(0,-3).replace(/[\\*_<>[\]\x60]/g,'\\$&')+'\n\n'+it.text.trimEnd());
    download(t('batch')+'.md',markdown(parts.join('\n\n---\n\n')+'\n'))
   }
  }catch(e){msg(t(e.message))}
 }
 if(list.length!==queue.length)modal('partial',[[null,list.length+' / '+queue.length+' '+t('ready')]],save);else save()
}
function samples(){
 const cn=lang==='zh';
 const text=cn?'<h1>春日市集计划</h1><p>周六上午，在河畔花园办一场小型市集。</p><h2>当天安排</h2><table><tr><th>时间</th><th>事项</th><th>负责人</th></tr><tr><td>08:30</td><td>布置摊位</td><td>小林</td></tr><tr><td>10:00</td><td>开放入场</td><td>阿月</td></tr></table><h2>物品清单</h2><ul><li>折叠桌和遮阳伞</li><li>手写价签、胶带和笔</li></ul>':'<h1>Spring market plan</h1><p>A Saturday morning market at the riverside garden.</p><h2>Schedule</h2><table><tr><th>Time</th><th>Task</th><th>Owner</th></tr><tr><td>08:30</td><td>Set up stalls</td><td>Lin</td></tr><tr><td>10:00</td><td>Open the gates</td><td>Yue</td></tr></table><h2>Packing list</h2><ul><li>Tables and umbrellas</li><li>Price cards, tape and pens</li></ul>';
 const csv=cn?'物品,数量,单位\n明信片,80,张\n帆布袋,20,个\n花束,30,束':'Item,Quantity,Unit\nPostcards,80,cards\nTote bags,20,bags\nBouquets,30,bunches';
 add([new File([text],t('example')+'.html'),new File([csv],(cn?'备货清单':'Inventory')+'.csv')])
}
$('sample').onclick=samples;
$('engine').onchange=()=>{$('engineNotice').hidden=$('engine').value==='local'};
$('browse').onclick=$('more').onclick=()=>$('files').click();
$('target').onclick=e=>{if(!e.target.closest('button'))$('files').click()};
$('files').onchange=e=>{const files=Array.from(e.target.files);e.target.value='';add(files)};
$('source').onclick=()=>{mode='source';show();$('editor').focus()};
$('preview').onclick=()=>{mode='preview';show()};
$('editor').oninput=()=>{current.text=$('editor').value;metrics();drawList()};
$('undo').onclick=()=>modal('revertAsk',[[null,t('lose')]],()=>{current.text=current.original;redraw()});
$('download').onclick=()=>download(current.name,markdown(current.text));
$('copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(current.text);msg(t('copyOk'))}catch{mode='source';show();$('editor').select();msg(t('manual'))}
};
$('reset').onclick=()=>modal('clearAsk',[[null,t('clearHint')]],()=>{queue=[];current=null;mode='preview';$('editor').value='';$('paper').replaceChildren();redraw()});
$('pack').onclick=()=>batch(true);$('merge').onclick=()=>batch(false);
$('language').onclick=()=>{lang=lang==='zh'?'en':'zh';try{localStorage.setItem('mozhou-lang',lang)}catch{}localize()};
$('help').onclick=()=>modal('help',[1,2,3].map(n=>[t('help'+n),t('help'+n+'p')+(n===1?' '+(info?.formats||[]).join(' · '):'')]));
$('close').onclick=()=>$('dialog').close();
window.addEventListener('dragenter',e=>{if(e.dataTransfer.types.includes('Files')){e.preventDefault();dragDepth++;$('overlay').hidden=false}});
window.addEventListener('dragover',e=>{if(e.dataTransfer.types.includes('Files'))e.preventDefault()});
window.addEventListener('dragleave',()=>{if(--dragDepth<=0){dragDepth=0;$('overlay').hidden=true}});
window.addEventListener('drop',e=>{
 e.preventDefault();$('overlay').hidden=true;dragDepth=0;
 if(!document.querySelector('dialog[open]'))add(Array.from(e.dataTransfer.files))
});
window.addEventListener('beforeunload',e=>{if(queue.some(it=>it.text!==it.original)){e.preventDefault();e.returnValue=''}});
localize();connect().catch(()=>msg(t('offline')));
setInterval(()=>connect().catch(()=>{}),120000);

