'use strict';
(() => {
 const form=document.getElementById('product-login');
 if(form)form.addEventListener('submit',async event=>{
  event.preventDefault();const button=form.querySelector('button'), message=document.getElementById('login-message');
  button.disabled=true;message.textContent='Signing in…';
  try{
   const response=await fetch('/api/login',{method:'POST',cache:'no-store',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:form.elements.username.value,password:form.elements.password.value})});
   const value=await response.json();if(!response.ok)throw Error(value.error||'Sign-in unavailable. Please try again.');
   form.elements.password.value='';location.assign('/app');
  }catch(error){message.textContent=error.message;form.elements.password.value='';}
  finally{button.disabled=false;}
 });
 const dashboard=document.getElementById('product-dashboard');if(!dashboard)return;
 const select=document.getElementById('dashboard-farm'), message=document.getElementById('dashboard-message');
 let csrf='',generation=0;
 const refresh=document.getElementById('dashboard-refresh'),retry=document.getElementById('dashboard-retry'),updated=document.getElementById('dashboard-updated'),identity=document.getElementById('farm-identity');
 function farmOverview(result){const farm=result.farms.find(f=>String(f.id)===select.value);identity.hidden=!farm;if(!farm)return;document.getElementById('farm-identity-title').textContent=farm.name;const cards=result.fields.map(f=>{const card=document.createElement('article'),title=document.createElement('h3'),crop=document.createElement('p'),meta=document.createElement('small');title.textContent=f.name;crop.textContent='Recorded crop: '+f.crop;meta.textContent='Field record #'+f.id;card.append(title,crop,meta);return card;});if(!cards.length){const empty=document.createElement('p');empty.className='record-empty';empty.textContent='No field records in this view. Use Records to add a field if your role permits it.';cards.push(empty);}document.getElementById('farm-identity-fields').replaceChildren(...cards);}
 const clear=()=>{for(const id of ['field-count','observation-count','task-count'])document.getElementById(id).textContent='—';};
 async function load(){
  const current=++generation;clear();message.textContent='Loading authorised records…';select.disabled=true;dashboard.setAttribute('aria-busy','true');refresh.disabled=true;retry.hidden=true;updated.textContent='';identity.hidden=true;message.dataset.state='loading';
  try{
   const response=await fetch('/api/workspace'+(select.value?'?farm_id='+encodeURIComponent(select.value):''),{cache:'no-store'});
   if(response.status===401){location.assign('/signin');return;}
   const result=await response.json();if(current!==generation)return;
   if(!response.ok)throw Error(result.error||'Could not retrieve records.');
   csrf=result.csrf;document.getElementById('dashboard-admin').hidden=!result.can_create_farm;
   const selected=select.value;select.replaceChildren(new Option('Choose an assigned farm',''),...result.farms.map(f=>new Option(f.name+' · '+f.role,String(f.id))));
   select.value=result.farms.some(f=>String(f.id)===selected)?selected:'';
   if(select.value){document.getElementById('field-count').textContent=String(result.fields.length);document.getElementById('observation-count').textContent=String(result.observations.length);document.getElementById('task-count').textContent=String(result.tasks.length);}
   farmOverview(result);message.dataset.state='ready';updated.textContent='Records retrieved at '+new Date().toLocaleTimeString();
   message.textContent=!result.farms.length?'No farm has been assigned. Ask your operator to add the correct membership.':select.value?'Stored records loaded. Empty counts mean no records in this view.':'Choose a farm to see its records. No farm statistics are assumed.';
  }catch(error){message.textContent=error.message+' Choose Retry loading records to try again.';message.dataset.state='error';retry.hidden=false;}
  finally{if(current===generation){select.disabled=false;refresh.disabled=false;dashboard.setAttribute('aria-busy','false');}}
 }
 select.addEventListener('change',load);refresh.addEventListener('click',load);retry.addEventListener('click',load);
 document.getElementById('product-logout').addEventListener('click',async event=>{
  event.target.disabled=true;
  try{
   const response=await fetch('/api/logout',{method:'POST',cache:'no-store',headers:{'Content-Type':'application/json','X-Nexus-CSRF':csrf},body:'{}'});
   if(!response.ok&&response.status!==401)throw Error('Could not sign out. Retry or close this private browser session.');
   ++generation;clear();select.replaceChildren();csrf='';location.assign('/signin');
  }catch(error){message.textContent=error.message;event.target.disabled=false;}
 });
 load();
})();
