'use strict';
(()=>{
 const root=document.getElementById('livestock-workspace');if(!root)return;
 const $=id=>document.getElementById(id),farm=$('livestock-farm'),source=$('livestock-source'),message=$('livestock-message');
 const forms=[...root.querySelectorAll('form[data-kind]')];let state=null,offset=0,busy=false,writing=false;
 const pending=new Map();
 const dirty=()=>forms.some(f=>f.dataset.dirty==='true');
 function say(text){message.textContent=text;}
 function lock(value){busy=value;root.setAttribute('aria-busy',String(value));root.querySelectorAll('button,input,select,textarea').forEach(n=>n.disabled=value);}
 function option(select,value,label){const o=document.createElement('option');o.value=value;o.textContent=label;select.append(o);}
 function fill(select,values){const previous=select.value;select.replaceChildren();option(select,'','Choose…');for(const [id,label] of values)option(select,String(id),label);if(values.some(([id])=>String(id)===previous))select.value=previous;}
 function list(id,rows,render){const box=$(id);box.replaceChildren();if(!rows.length){const p=document.createElement('p');p.className='empty';p.textContent='No records on this page. Create a record if you have permission, or check another page/source.';box.append(p);return;}for(const row of rows){const article=document.createElement('article');article.className='record-card';const [title,details]=render(row);const h=document.createElement('h3');h.textContent=title;article.append(h);for(const line of details){const p=document.createElement('p');p.textContent=line;article.append(p);}box.append(article);}}
 function renderAnimals(){
  const box=$('livestock-animals');box.replaceChildren();if(!state)return;
  const q=$('livestock-search').value.trim().toLowerCase(),species=$('livestock-filter').value;
  const animals=state.animals.filter(a=>(!species||a.species===species)&&(!q||[a.identifier,a.name,a.breed].some(v=>String(v||'').toLowerCase().includes(q))));
  $('livestock-filter-count').textContent=`${animals.length} of ${state.animals.length} animals on this page. Filters do not change saved records.`;
  if(!animals.length){const p=document.createElement('p');p.className='empty';p.textContent='No matching animals on this page. Clear the filters or check another page/source.';box.append(p);return;}
  const table=document.createElement('table');table.className='animal-registry';const caption=document.createElement('caption');caption.textContent='Registered animals · current saved identity';table.append(caption);
  const head=document.createElement('thead'),tr=document.createElement('tr');for(const title of ['Identification','Species','Breed','Sex','Birth date','Group','History']){const th=document.createElement('th');th.scope='col';th.textContent=title;tr.append(th);}head.append(tr);table.append(head);const body=document.createElement('tbody');
  for(const a of animals){const row=document.createElement('tr');const group=state.groups.find(g=>g.id===a.group_id);for(const text of [a.identifier+(a.name?' · '+a.name:''),a.species,a.breed||'Not recorded',a.sex,a.born_on||'Not recorded',a.group_id?(group?.name||'Group #'+a.group_id):'Unassigned',`Animal #${a.id} · revision ${a.revision||0}`]){const cell=document.createElement('td');cell.textContent=text;row.append(cell);}body.append(row);}table.append(body);box.append(table);
 }
 $('livestock-search').addEventListener('input',renderAnimals);
 $('livestock-filter').addEventListener('change',renderAnimals);
 function render(){
  $('livestock-editors').hidden=!state.can_write;
  $('livestock-scope').textContent=state.farm_id?`${source.value==='test'?'Test':'Actual'} record view · ${state.can_write?'Owner/editor: you can add records.':'Viewer: read only.'} Record counts describe saved entries, not a physical headcount.`:'Choose an assigned farm. No farm activity is assumed.';
  const selectedSpecies=$('livestock-filter').value;const filter=$('livestock-filter');filter.replaceChildren();option(filter,'','All species');state.species.forEach(s=>option(filter,s,s));filter.value=selectedSpecies;
  const species=state.species.map(s=>[s,s]);root.querySelectorAll('select[name=species]').forEach(s=>fill(s,species));
  fill($('animal-group'),state.groups.map(g=>[g.id,`${g.name} · ${g.species} · group #${g.id}`]));
  fill($('care-target'),[...state.animals.map(a=>['animal:'+a.id,`${a.identifier} · animal #${a.id}`]),...state.groups.map(g=>['group:'+g.id,`${g.name} · group #${g.id}`])]);
  for(const id of ['correction-animal','movement-animal'])fill($(id),state.animals.map(a=>[a.id,`${a.identifier} · revision ${a.revision||0}`]));
  fill($('movement-group'),[['unassigned','No group assigned'],...state.groups.map(g=>[g.id,`${g.name} · ${g.species} · group #${g.id}`])]);
  list('livestock-history',state.history||[],h=>[`${h.kind==='movement'?'Group reassignment':'Correction'} · animal #${h.animal_id} · revision ${h.revision}`,[new Date(h.created_at).toLocaleString(),...Object.entries(h.changes).map(([key,value])=>`${({name:'Animal name',breed:'Breed',sex:'Recorded sex',born_on:'Birth date',group_id:'Group assignment'})[key]||key}: ${h.previous[key]===null?'not recorded':String(h.previous[key])||'not recorded'} → ${value===null?'not recorded':String(value)||'not recorded'}`),`Reason: ${h.reason}`,`History record #${h.id} · Original registration preserved`]]);
  list('livestock-groups',state.groups,g=>[g.name,[`${g.group_type} · ${g.species} · group #${g.id}`,`Registered ${new Date(g.created_at).toLocaleString()}`]]);
  renderAnimals();
  list('livestock-care',state.care,c=>[`${c.category} observation · ${c.target_kind} #${c.target_id}`,[new Date(c.observed_at).toLocaleString(),c.note,`Care record #${c.id} · Reported observation, not a diagnosis`]]);
  const totals=state.totals;$('livestock-page').textContent=state.farm_id?`Page ${offset/100+1}. Saved totals: ${totals.groups||0} groups, ${totals.animals||0} animals, ${totals.care||0} care observations, ${totals.history||0} history entries. Up to 100 of each per page.`:'';
  $('livestock-previous').hidden=offset===0;$('livestock-next').hidden=!state.has_next;
 }
 async function load(){
  lock(true);say('Loading authorised livestock records…');$('livestock-editors').hidden=true;
  ['livestock-groups','livestock-animals','livestock-care','livestock-history'].forEach(id=>$(id).replaceChildren());
  try{const q=new URLSearchParams({source:source.value,offset:String(offset)});if(farm.value)q.set('farm_id',farm.value);
   const response=await fetch('/api/livestock?'+q,{cache:'no-store'});const value=await response.json();if(!response.ok)throw Error(value.error||'Could not load records');state=value;
   const selected=farm.value;fill(farm,state.farms.map(f=>[f.id,f.name+' · '+f.role]));farm.value=selected;
   render();say('Stored records loaded. Basic registration, care notes and traceable history.');
  }catch(e){state=null;say(e.message+' Use Refresh records to retry.');}finally{lock(false);}
 }
 function discard(){if(!dirty())return true;if(!confirm('Discard unsaved livestock entries? They are not stored offline.'))return false;forms.forEach(f=>{f.reset();f.dataset.dirty='false';});pending.clear();return true;}
 for(const select of [farm,source]){let previous=select.value;select.addEventListener('focus',()=>{previous=select.value;});select.addEventListener('change',()=>{if(!discard()){select.value=previous;return;}previous=select.value;offset=0;load();});}
 $('livestock-refresh').addEventListener('click',()=>{if(!busy&&discard())load();});
 for(const [id,step] of [['livestock-previous',-100],['livestock-next',100]])$(id).addEventListener('click',()=>{if(!busy&&discard()){offset+=step;load();}});
 for(const form of forms){
  form.addEventListener('input',()=>{form.dataset.dirty='true';});form.addEventListener('change',()=>{form.dataset.dirty='true';});
  form.addEventListener('submit',async event=>{
   event.preventDefault();if(busy||!state?.can_write||!farm.value)return;
   const kind=form.dataset.kind,values=Object.fromEntries(new FormData(form));
   if(kind==='group')values.group_type=values.species==='poultry'?'flock':values.species==='fish'?'batch':'herd';
   if(kind==='animal'){values.group_id=values.group_id?Number(values.group_id):null;values.born_on=values.born_on||null;}
   if(kind==='care'){const [type,id]=values.target.split(':');delete values.target;values.target_kind=type;values.target_id=Number(id);values.observed_at=values.observed_at?new Date(values.observed_at).toISOString():null;}
   if(kind==='correction'||kind==='movement'){
    values.animal_id=Number(values.animal_id);const animal=state.animals.find(a=>a.id===values.animal_id);if(!animal){say('Refresh and choose an accessible animal.');return;}
    values.expected_revision=animal.revision||0;
    if(kind==='movement')values.group_id=values.group_id==='unassigned'?null:Number(values.group_id);
    else{values.changes={[values.field]:values.field==='born_on'?(values.value||null):values.value};delete values.field;delete values.value;}
   }
   const payload={farm_id:Number(farm.value),source:source.value,kind,values};const key=JSON.stringify(payload);const old=pending.get(form);const request_id=old?.key===key?old.id:crypto.randomUUID();pending.set(form,{key,id:request_id});
   writing=true;lock(true);say('Saving the record…');
   try{const r=await fetch('/api/livestock',{method:'POST',cache:'no-store',headers:{'Content-Type':'application/json','X-Nexus-CSRF':state.csrf},body:JSON.stringify({...payload,request_id})});const saved=await r.json();if(!r.ok)throw Error(saved.error||'Save failed');
    form.reset();form.dataset.dirty='false';pending.delete(form);offset=0;await load();say(`Saved ${kind} record #${saved.id}${saved.reused?' (confirmed earlier save)':''}.${state?'':' Reload failed; use Refresh records.'}`);
   }catch(e){say(e.message+' Entries remain in this tab. Refresh to inspect records; a manual retry of unchanged content uses the same save identifier.');}finally{writing=false;lock(false);}
  });
 }
 window.addEventListener('beforeunload',e=>{if(dirty()||writing){e.preventDefault();e.returnValue='';}});
 load();
})();
