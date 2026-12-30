'use strict';
/* Shared selection rules are exported for focused Node tests; no DOM in tests. */
const NexusResourceRules={
 references(rows,kind,field,source){return rows.filter(r=>r.kind===kind&&r.field_id===Number(field)&&r.payload.source===source);},
 localInput(iso){if(!iso)return '';const d=new Date(iso);if(!Number.isFinite(d.getTime()))return '';const pad=x=>String(x).padStart(2,'0');let value=`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;if(d.getSeconds()||d.getMilliseconds())value+=':'+pad(d.getSeconds());if(d.getMilliseconds())value+='.'+String(d.getMilliseconds()).padStart(3,'0').replace(/0+$/,'');return value;},
 timestamp(value){if(!value)return null;const d=new Date(value);if(!Number.isFinite(d.getTime()))throw Error('Use a valid date and time');return d.toISOString();},
 payload(spec,values,original={}){const result={};for(const f of spec.fields){const value=values[f.key];result[f.key]=value===''?null:f.type==='reference'?Number(value):f.type==='datetime'?(original[f.key]&&this.localInput(original[f.key])===value?original[f.key]:this.timestamp(value)):value;}return result;}
};
if(typeof module!=='undefined')module.exports=NexusResourceRules;
if(typeof document!=='undefined')(()=>{
 const $=id=>document.getElementById(id);if(!$('resource-workspace'))return;
 let state=null,csrf='',offset=0,busy=false,dirty=false,editing=null,acceptedFilters=null,renderedKind='',originalValues={};
 const ids=['resource-farm','resource-field','resource-source','resource-kind','resource-history'];
 const node=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=String(text);if(cls)n.className=cls;return n;};
 const message=text=>{$('resource-message').textContent=text;};
 function values(){return Object.fromEntries(ids.map(id=>[id,$(id).value]));}
 function remember(){acceptedFilters=values();}
 function revert(){if(acceptedFilters)for(const id of ids)$(id).value=acceptedFilters[id];}
 function confirmDiscard(){return !dirty||window.confirm('Discard the unsaved resource entry? It is not stored offline.');}
 function lock(){document.querySelectorAll('#resource-workspace input,#resource-workspace select,#resource-workspace textarea,#resource-workspace button').forEach(c=>c.disabled=busy);$('entry-source').disabled=true;if(editing)for(const id of ['entry-kind','entry-field'])$(id).disabled=true;}
 async function run(work){if(busy)return;busy=true;lock();try{await work();}catch(error){message(error.message);}finally{busy=false;lock();}}
 async function api(path,data){
  const response=await fetch(path,{method:data?'POST':'GET',cache:'no-store',headers:data?{'Content-Type':'application/json','X-Nexus-CSRF':csrf}:{},body:data?JSON.stringify(data):undefined});
  const value=await response.json();
  if(!response.ok){if(response.status===401){message('Session expired. Sign in in another tab, then refresh these records to keep this unsaved draft.');throw Error('Session expired. Open Sign in in another tab; this page has not saved your draft.');}throw Error(value.error||'Records could not be loaded.');}
  return value;
 }
 function options(control,items,placeholder,previous){control.replaceChildren(new Option(placeholder,''),...items.map(x=>new Option(x.label,String(x.value))));control.value=items.some(x=>String(x.value)===String(previous))?String(previous):'';}
 function refreshReferences(){
  if(!state)return;const spec=state.specs[$('entry-kind').value];if(!spec)return;
  for(const f of spec.fields){if(f.type!=='reference')continue;const c=$('resource-value-'+f.key);if(!c)continue;const before=c.value;
   const rows=NexusResourceRules.references(state.references,f.ref,$('entry-field').value,$('entry-source').value);
   options(c,rows.map(r=>({value:r.record_id,label:'#'+r.record_id+' · '+r.payload.values.name})),`Choose ${f.ref} in this field and source`,before);
  }
 }
 function editor(specValues={}){
  const spec=state.specs[$('entry-kind').value];if(!spec)return;
  renderedKind=$('entry-kind').value;originalValues=specValues;
  $('resource-purpose').textContent=spec.purpose;$('resource-effect').textContent=spec.effect;
  const fields=[];
  for(const f of spec.fields){
   const label=node('label',f.label+(f.required?'':' (optional)'));let c;
   if(f.type==='select'||f.type==='reference'){
    c=node('select');if(f.type==='select')c.replaceChildren(new Option('Choose…',''),...f.options.map(x=>new Option(x,x)));
   }else if(f.type==='textarea'){c=node('textarea');c.rows=3;c.maxLength=3000;}
   else{c=node('input');c.type=f.type==='datetime'?'datetime-local':f.type==='date'?'date':'text';if(f.type==='datetime')c.step='any';if(f.type==='quantity'||f.type==='signed_quantity'||f.type==='money')c.inputMode='decimal';c.maxLength=300;}
   c.id='resource-value-'+f.key;c.name=f.key;c.required=f.required;
   if(f.type!=='reference')c.value=f.type==='datetime'?NexusResourceRules.localInput(specValues[f.key]):specValues[f.key]??'';
   label.append(c);fields.push(label);
  }
  $('resource-value-fields').replaceChildren(...fields);refreshReferences();
  for(const f of spec.fields)if(f.type==='reference')$('resource-value-'+f.key).value=specValues[f.key]===undefined?'':String(specValues[f.key]);
 }
 function startNew(){editing=null;dirty=false;$('resource-editor-title').textContent='Add a resource record';$('resource-edit-state').hidden=true;$('resource-save').textContent='Save record';$('entry-reason').value='';editor();lock();}
 function correct(record){
  if(!confirmDiscard())return;
  if(!record.is_current){message('Only current records can be corrected. Refresh to find the latest version.');return;}
  editing={record_id:record.record_id,base_id:record.id};
  $('entry-kind').value=record.kind;$('entry-field').value=String(record.field_id);$('entry-source').value=record.payload.source;
  editor(record.payload.values);$('entry-reason').value='';dirty=false;
  $('resource-editor-title').textContent='Correct current resource record';$('resource-edit-state').hidden=false;
  $('resource-edit-state').textContent=`Correcting record #${record.record_id}, version #${record.id}. The previous version remains. Type, field and source are frozen.`;
  $('resource-save').textContent='Save correction';lock();$('resource-editor').scrollIntoView({behavior:'auto',block:'start'});$('entry-reason').focus();
 }
 function balances(){
  const cards=state.balances.map(b=>{
   const card=node('article',undefined,'card resource-balance');card.append(node('span',state.source==='test'?'Test records':'Actual records','badge'),node('h3',b.name));
   const values=node('div',undefined,'balance-values');
   for(const [label,key] of [['Recorded balance','balance'],['Reserved','reserved'],['Available','available']]){const item=node('div');item.append(node('strong',b[key]+' '+b.unit),node('span',label));values.append(item);}
   card.append(values,node('p',b.low_stock===null?'No low-stock marker recorded.':b.low_stock?'At or below your recorded low-stock marker.':'Above your recorded low-stock marker.'));
   return card;
  });
  $('resource-balances').replaceChildren(...(cards.length?cards:[node('p',state.farm_id?'No supply records for this field and source. Add a catalogue item, then record opening stock as a receipt.':'Choose an assigned farm to view its balances.','empty')]));
 }
 function records(){
  const rows=state.entries.map(r=>{
   const card=node('article',undefined,'card resource-record'),spec=state.specs[r.kind];
   card.append(node('span',(r.payload.source==='test'?'Test':'Actual')+' · '+(r.is_current?'Current':'Historical'),'badge'),node('h3',spec.title+' · #'+r.record_id));
   const field=state.fields.find(f=>f.id===r.field_id);
   card.append(node('p',`Version #${r.id} · ${field?field.name:'Field #'+r.field_id} · ${r.recorded_at}`,'status-line'));
   const list=node('dl');for(const f of spec.fields){list.append(node('dt',f.label),node('dd',r.payload.values[f.key]??'Unknown'));}
   card.append(list,node('p','Reported by '+r.payload.reporter+' · Reason: '+r.payload.reason));
   if(r.previous_id)card.append(node('p','Preserves previous version #'+r.previous_id,'status-line'));
   if(state.can_write&&r.is_current){const button=node('button','Correct current record');button.type='button';button.addEventListener('click',()=>correct(r));card.append(button);}
   return card;
  });
  $('resource-records').replaceChildren(...(rows.length?rows:[node('p','No records match this view. Select a farm or adjust the source and type filters.','empty')]));
  $('resource-previous').hidden=state.page.offset===0;$('resource-next').hidden=!state.page.has_next;
  $('resource-page').textContent=`Showing ${state.entries.length} of ${state.page.total} matching records · ${state.history?'correction history':'current versions'}`;
 }
 async function load(preserve=false){
  const farm=$('resource-farm').value,field=$('resource-field').value;
  const q=new URLSearchParams({source:$('resource-source').value,kind:$('resource-kind').value,history:$('resource-history').value,offset:String(offset)});
  if(farm)q.set('farm_id',farm);if(field)q.set('field_id',field);
  const result=await api('/api/protected-resources?'+q);state=result;csrf=result.csrf;
  options($('resource-farm'),result.farms.map(f=>({value:f.id,label:f.name+' · '+f.role})),'Choose a farm',farm);
  options($('resource-field'),result.fields.map(f=>({value:f.id,label:f.name+' · '+f.crop})),'All fields',field);
  if(!$('entry-kind').options.length){$('entry-kind').replaceChildren(...Object.entries(result.specs).map(([key,s])=>new Option(s.title,key)));$('entry-kind').value='supply';options($('resource-kind'),Object.entries(result.specs).map(([key,s])=>({value:key,label:s.title})),'All enabled types',$('resource-kind').value);}
  const previous=$('entry-field').value;
  options($('entry-field'),result.fields.map(f=>({value:f.id,label:f.name+' · '+f.crop})),'Choose the record field',preserve?previous:field);
  if(!preserve){$('entry-source').value=result.source;startNew();}else refreshReferences();
  $('resource-editor').hidden=!result.can_write;
  $('resource-scope').textContent=result.farm_id?`${result.source==='test'?'Test records only':'Actual records only'} · ${result.can_write?'Owner/editor entry access':'Viewer: read only'} · Values are user-reported.`:'No farm selected. Your account does not receive a farm merely by signing in.';
  balances();records();remember();message(result.farm_id?'Saved records refreshed. Unsaved form entries are not autosaved.':'Choose an assigned farm to get started.');
 }
 $('resource-record-form').addEventListener('input',event=>{if(event.target.id!=='entry-kind')dirty=true;});
 $('resource-filter-form').addEventListener('submit',event=>{event.preventDefault();run(()=>load(true));});
 for(const id of ids)$(id).addEventListener('change',()=>{
  if(!confirmDiscard()){revert();return;}
  if(id==='resource-farm'){$('resource-field').value='';}
  dirty=false;editing=null;offset=0;run(()=>load(false));
 });
 $('entry-kind').addEventListener('change',()=>{if(!confirmDiscard()){$('entry-kind').value=renderedKind;return;}startNew();});
 for(const id of ['entry-field','entry-source'])$(id).addEventListener('change',()=>{refreshReferences();dirty=true;});
 $('resource-new').addEventListener('click',()=>{if(confirmDiscard())startNew();});
 $('resource-next').addEventListener('click',()=>{offset+=state.page.limit;run(()=>load(true));});
 $('resource-previous').addEventListener('click',()=>{offset=Math.max(0,offset-state.page.limit);run(()=>load(true));});
 $('resource-record-form').addEventListener('submit',event=>{event.preventDefault();run(async()=>{
  if(!state.can_write||!state.farm_id)throw Error('Select an editable assigned farm.');
  const kind=$('entry-kind').value,spec=state.specs[kind];const fields=Object.fromEntries(spec.fields.map(f=>[f.key,$('resource-value-'+f.key).value]));
  const payload={farm_id:state.farm_id,field_id:Number($('entry-field').value),kind,source:$('entry-source').value,reason:$('entry-reason').value,values:NexusResourceRules.payload(spec,fields,originalValues),...(editing||{})};
  const result=await api('/api/protected-resources',payload);dirty=false;editing=null;offset=0;startNew();
  const confirmation=result.reused?`Existing record #${result.record_id} reused; no duplicate was inserted. Review the latest stored version.`:`Saved record #${result.record_id}, version #${result.id}.`;
  try{await load(false);message(confirmation);}
  catch(error){message(confirmation+' Records could not refresh. Use Refresh records before entering more data. '+error.message);}
 });});
 window.addEventListener('beforeunload',event=>{if(dirty){event.preventDefault();event.returnValue='';}});
 remember();run(()=>load());
})();
