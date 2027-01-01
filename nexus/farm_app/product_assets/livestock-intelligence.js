'use strict';
(()=>{
 const root=document.getElementById('livestock-intelligence');if(!root)return;
 const $=id=>document.getElementById(id),farm=$('intel-farm'),source=$('intel-source'),animal=$('intel-animal');
 const forms=[...root.querySelectorAll('form[data-intel-kind]')],pending=new Map();let state=null,offset=0,busy=false,writing=false;
 const labels={weight:'Weight',care_plan:'Care plan',care_complete:'Reported care completion',production:'Production',intelligence_review:'Human evidence review',registration:'Original registration',care:'Care observation',correction:'Record correction',movement:'Group reassignment'};
 const productLabels={milk:'milk',eggs:'eggs',liveweight_output:'liveweight output'};
 function node(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
 function say(text){$('intel-message').textContent=text;}
 function lock(value){busy=value;root.setAttribute('aria-busy',String(value));root.querySelectorAll('button,input,textarea,select').forEach(n=>n.disabled=value);}
 function fill(select,options,blank='Choose…'){const old=select.value;select.replaceChildren(new Option(blank,''));for(const [id,title] of options)select.append(new Option(title,String(id)));if(options.some(([id])=>String(id)===old))select.value=old;}
 function card(box,title,lines){const a=node('article');a.className='record-card';a.append(node('h3',title));for(const line of lines)a.append(node('p',line));box.append(a);}
 function date(value){return new Date(value).toLocaleString();}
 function dirty(){return forms.some(f=>f.dataset.dirty==='true');}
 function discard(){if(!dirty())return true;if(!confirm('Discard unsaved evidence entries? They are stored in this tab only.'))return false;for(const f of forms){f.reset();f.dataset.dirty='false';delete f.dataset.snapshot;}pending.clear();return true;}
 function filterAnimals(){const directory=state?.intelligence?.directory||[],q=$('intel-search').value.trim().toLocaleLowerCase(),selected=animal.value;
  fill(animal,directory.filter(a=>String(a.id)===selected||`${a.identifier} ${a.name}`.toLocaleLowerCase().includes(q)).map(a=>[a.id,`${a.identifier}${a.name?' · '+a.name:''} · ${a.species}`]),'Choose an animal');
 }
 function chart(trend){const box=$('intel-chart');box.replaceChildren();const points=trend.points.slice(-20),table=node('table'),head=node('tr');head.append(node('th','Scale reading time'),node('th','Kilograms'));table.append(head);
  for(const p of [...points].reverse()){const tr=node('tr');tr.append(node('td',date(p.at)),node('td',String(p.kg)));table.append(tr);}$('intel-weights').replaceChildren(table);
  if(points.length<2){box.append(node('p','Add at least two scale readings to display a line. Estimates are excluded.'));return;}
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 500 210');svg.setAttribute('role','img');svg.setAttribute('aria-label','Latest twenty scale readings. Exact values are in the table.');
  const title=document.createElementNS(ns,'title');title.textContent='Recorded scale weights in kilograms; no prediction';svg.append(title);
  const times=points.map(p=>new Date(p.at).getTime()),minT=Math.min(...times),maxT=Math.max(...times),weights=points.map(p=>p.kg),min=Math.min(...weights),max=Math.max(...weights);
  const line=document.createElementNS(ns,'polyline');line.setAttribute('points',points.map((p,i)=>`${40+430*(times[i]-minT)/(maxT-minT||1)},${170-135*(p.kg-min)/(max-min||1)}`).join(' '));line.setAttribute('fill','none');line.setAttribute('stroke','#176346');line.setAttribute('stroke-width','3');svg.append(line);
  for(const [x,y,text] of [[8,20,`${max} kg`],[8,185,`${min} kg`],[40,205,new Date(points[0].at).toLocaleDateString()],[340,205,new Date(points.at(-1).at).toLocaleDateString()]]){const t=document.createElementNS(ns,'text');t.setAttribute('x',x);t.setAttribute('y',y);t.setAttribute('font-size','12');t.setAttribute('fill','#123d2a');t.textContent=text;svg.append(t);}box.append(svg,node('p','Latest twenty scale readings. The endpoint average uses the first and last stored scale readings, not just these chart points.'));
 }
 function details(item){const d=item.details;if(typeof d==='string')return [d];
  if(item.kind==='weight')return [`${d.kg} kg · ${d.method==='scale'?'scale reading':'estimate (excluded from trend)'}`,d.note];
  if(item.kind==='care_plan')return [d.title,`Due ${d.due_on} (UTC calendar)`,d.note];
  if(item.kind==='care_complete')return [`Plan #${d.plan_id}`,d.note];
  if(item.kind==='production')return [`${d.quantity} ${d.unit} · ${productLabels[d.product]} · ${d.observed_on}`,d.note];
  if(item.kind==='intelligence_review')return [`Review outcome: ${d.decision}`,d.note,`Snapshot ${d.snapshot_id}`];
  return [d.reason||'',...Object.entries(d.changes||{}).map(([k,v])=>`${k}: ${d.previous[k]??'not recorded'} → ${v??'not recorded'}`)];
 }
 function render(){const intel=state.intelligence,profile=intel?.profile;$('intel-summary').replaceChildren();$('intel-selected').hidden=!profile;$('intel-editors').hidden=!profile||!state.can_write;
  $('intel-scope').textContent=farm.value?`${source.value==='test'?'Test':'Actual'} record view · ${state.can_write?'Owner/editor can add evidence.':'Viewer: read only.'} No records are independently verified by this engine.`:'Choose an assigned farm.';
  filterAnimals();if(!intel)return;
  const s=intel.summary;card($('intel-summary'),'Stored identities',[`${s.registered_animals} registered animals · ${s.registered_groups} registered groups`,Object.entries(s.by_species).filter(([,n])=>n).map(([k,n])=>`${k}: ${n}`).join(' · ')||'No species recorded',...s.groups.map(g=>`${g.name}: ${g.registered_members} stored member assignments`)]);
  card($('intel-summary'),'Your care plans',[`${s.open_plans} open · ${s.overdue_plans} past due date`,`Evaluated on ${intel.as_of_date} (UTC). No external reminders sent.`]);
  card($('intel-summary'),'All saved production totals',Object.entries(s.production).map(([k,v])=>`${productLabels[k]}: ${v.records?v.quantity+' '+v.unit+' across '+v.records+' daily records':'no records'}`));
  if(!profile)return;
  const a=profile.animal;$('intel-profile').replaceChildren(node('h3',`${a.identifier} · ${a.name||'Unnamed animal'}`),node('p',`${a.species} · Breed: ${a.breed||'not recorded'} · Sex: ${a.sex} · Birth date: ${a.born_on||'unknown'}`),node('p',`Current revision ${a.revision} · ${a.group_id?'Group #'+a.group_id:'No group assigned'}`),node('p',`Engine ${intel.engine_version} · ${intel.provenance}`));
  const t=profile.trend;$('intel-trend').replaceChildren(node('p',t.status==='descriptive'?`${t.kg_per_day} kg/day descriptive endpoint average over ${t.span_days} days.`:'Insufficient scale evidence at least one day apart for a descriptive growth trend.'),node('p',`${t.sample_count} scale readings · ${t.estimated_count} estimates excluded`),node('p',t.formula),node('p',t.limitations));chart(t);
  $('intel-quality').replaceChildren(...(profile.quality.length?profile.quality:['The checked optional fields are present; accuracy is not independently verified.']).map(text=>node('li',text)));
  $('intel-signals').replaceChildren();for(const signal of profile.signals)card($('intel-signals'),signal.rule_id,[signal.explanation,signal.next_step,'Supporting records: '+(signal.evidence.map(e=>`${labels[e.kind]||e.kind} #${e.id}`).join(', ')||'Absence of scale records in this farm/source')]);if(!profile.signals.length)$('intel-signals').append(node('p','No configured rule triggered. This is not an assurance of health or safety.'));
  fill($('intel-plan'),profile.plans.filter(p=>!p.completed).map(p=>[p.id,`${p.title} · due ${p.due_on} · #${p.id}`]),'Choose an open plan');
  $('intel-timeline').replaceChildren();for(const item of intel.timeline)card($('intel-timeline'),`${labels[item.kind]||item.kind} #${item.id}`,[date(item.at),...details(item)]);
  $('intel-page').textContent=`Page ${offset/100+1} · ${intel.timeline_total} timeline records · ${intel.entries_total} intelligence entries`;$('intel-previous').hidden=offset===0;$('intel-next').hidden=!intel.has_next;
 }
 async function request(url,options){const r=await fetch(url,{cache:'no-store',...options});let value;try{value=await r.json();}catch{throw Error('Unable to read the server response. Your session may have expired.');}if(!r.ok)throw Error(value.error||'Request failed');return value;}
 function url(pageOffset=offset,snapshots=false){const q=new URLSearchParams({source:source.value,offset:String(pageOffset)});if(snapshots)q.set('snapshots','true');if(farm.value)q.set('farm_id',farm.value);if(animal.value)q.set('animal_id',animal.value);return '/api/livestock-intelligence?'+q;}
 async function load(){lock(true);say('Loading authorised farm evidence…');$('intel-selected').hidden=true;$('intel-editors').hidden=true;$('intel-summary').replaceChildren();
  try{const value=await request(url()),selected=farm.value;state=value;fill(farm,state.farms.map(f=>[f.id,`${f.name} · ${f.role}`]),'Choose a farm');farm.value=selected;render();say('Stored evidence loaded. Calculations are descriptive; signals require human review.');}
  catch(e){state=null;say(e.message+' Use Refresh evidence to retry.');}finally{lock(false);}
 }
 for(const select of [farm,source,animal]){let previous=select.value;select.addEventListener('focus',()=>previous=select.value);select.addEventListener('change',()=>{if(!discard()){select.value=previous;return;}previous=select.value;if(select!==animal){animal.value='';$('intel-search').value='';}offset=0;load();});}
 $('intel-search').addEventListener('input',filterAnimals);$('intel-refresh').addEventListener('click',()=>{if(!busy&&discard())load();});
 for(const [id,step] of [['intel-previous',-100],['intel-next',100]])$(id).addEventListener('click',()=>{if(!busy&&discard()){offset+=step;load();}});
 for(const form of forms){for(const name of ['input','change'])form.addEventListener(name,()=>{if(form.dataset.intelKind==='intelligence_review'&&form.dataset.dirty!=='true')form.dataset.snapshot=state?.intelligence?.profile?.snapshot_id||'';form.dataset.dirty='true';});
  form.addEventListener('submit',async event=>{event.preventDefault();if(busy||!state?.can_write||!state.intelligence?.profile)return;
   const kind=form.dataset.intelKind,values={...Object.fromEntries(new FormData(form)),animal_id:Number(animal.value)};
   if(kind==='weight'){values.kg=Number(values.kg);values.observed_at=new Date(values.observed_at).toISOString();}
   if(kind==='care_complete')values.plan_id=Number(values.plan_id);
   if(kind==='production'){values.quantity=Number(values.quantity);values.unit={milk:'litres',eggs:'count',liveweight_output:'kg'}[values.product];}
   if(kind==='intelligence_review')values.snapshot_id=form.dataset.snapshot||state.intelligence.profile.snapshot_id;
   const payload={farm_id:Number(farm.value),source:source.value,kind,values},key=JSON.stringify(payload),old=pending.get(form),request_id=old?.key===key?old.id:crypto.randomUUID();pending.set(form,{key,id:request_id});writing=true;lock(true);say('Saving evidence…');
   try{const saved=await request('/api/livestock',{method:'POST',headers:{'Content-Type':'application/json','X-Nexus-CSRF':state.csrf},body:JSON.stringify({...payload,request_id})});form.reset();form.dataset.dirty='false';delete form.dataset.snapshot;pending.delete(form);offset=0;await load();say(`Saved ${labels[kind]} #${saved.id}${saved.reused?' (confirmed earlier save)':''}.${state?'':' Use Refresh evidence to retrieve it.'}`);}
   catch(e){say(e.message+' Entries remain in this tab. Inspect stored evidence before manually retrying unchanged content.');}finally{writing=false;lock(false);}
  });
 }
 $('intel-export').addEventListener('click',async()=>{if(busy||!state?.intelligence?.profile)return;lock(true);say('Preparing the selected animal evidence pack…');
  try{const first=await request(url(0,true)),intel=first.intelligence;if(!intel?.profile||intel.profile.snapshot_id!==state.intelligence.profile.snapshot_id)throw Error('Evidence changed. Refresh before exporting.');
   const entries=[...intel.entries],timeline=[...intel.timeline];let more=intel.has_next,pageOffset=100;
   while(more){if(pageOffset>4000)throw Error('Evidence exceeds this export limit. Contact your operator.');const next=(await request(url(pageOffset,true))).intelligence;
    if(next.profile.snapshot_id!==intel.profile.snapshot_id||next.timeline_total!==intel.timeline_total||next.entries_total!==intel.entries_total)throw Error('Evidence changed during export. Refresh and retry.');entries.push(...next.entries);timeline.push(...next.timeline);more=next.has_next;pageOffset+=100;
   }
   const pack={format:'nexus-animal-evidence-v1',farm:first.farms.find(f=>f.id===Number(farm.value)),source:source.value,exported_at:new Date().toISOString(),engine_version:intel.engine_version,profile:intel.profile,entries,timeline,notice:'Private farmer-reported evidence; not a signed certificate, live sensor report or diagnosis. Public demonstration records are fictional.'};
   const blob=new Blob([JSON.stringify(pack,null,2)],{type:'application/json'}),href=URL.createObjectURL(blob),a=node('a');a.href=href;a.download=`nexus-farm-${farm.value}-animal-${animal.value}-evidence.json`;a.click();setTimeout(()=>URL.revokeObjectURL(href),1000);say('Evidence JSON prepared for download. Keep it private and share deliberately.');
  }catch(e){say(e.message+' No complete evidence pack was downloaded.');}finally{lock(false);}
 });
 addEventListener('beforeunload',e=>{if(dirty()||writing){e.preventDefault();e.returnValue='';}});load();
})();
