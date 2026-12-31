'use strict';
/* Presentation only: no payloads, requests, storage, or custom business rules. */
(() => {
 function start(){
  const roots=[...document.querySelectorAll('.legacy-content,#resource-workspace')];
  if(!roots.length)return;
  const seen=new WeakSet();let serial=0;
  const hints={
   'field-name':'Use the name you normally use for this plot.',
   'field-crop':'Enter the crop actually grown in this field.',
   'field-id':'Choose the field where you made this observation.',
   category:'Classify the observation. This does not confirm its cause.',
   source:'Record who or what supplied the observation; this is a reported source.',
   condition:'Choose unknown unless the condition was actually established.',
   'observed-at':'Optional. Leave blank to use submission time. Enter the actual local time if known.',
   moisture:'Optional. Leave blank if unmeasured. Zero means a measured zero, not missing information.',
   method:'A moisture value needs its matching measurement method.',
   note:'Describe visible facts, where you looked and what remains unknown. Saving also creates a review task.',
   'review-confirmed':'Approval records your review; it does not record that work has happened.',
   description:'Describe work already performed and its findings, rather than a future plan.',
   evidence:'Record what you observed afterwards and any limits. A reported change does not prove its cause.',
   'entry-reason':'Explain why you are adding this record or what a correction changes.',
   'entry-field':'Keep the resource record linked to the correct field.',
   'resource-value-quantity':'Use the item’s recorded unit. Check the workflow instructions before saving.',
   'resource-value-occurred_at':'Enter when this movement actually happened.',
  };
  const seasonHints={field_id:'A saved season stays linked to its original field.',name:'Use a recognisable season name.',variety:'Enter the reported crop variety.',area_ha:'Enter area in hectares. Check the unit before saving.',planting_date:'Enter the actual or stated planting date.',expected_harvest_date:'The expected harvest must be later than planting; it remains a plan.'};
  function enhance(){for(const root of roots)for(const control of root.querySelectorAll('form input,form select,form textarea')){
   if(seen.has(control))continue;seen.add(control);
   if(!control.id)control.id='record-field-'+(++serial);
   const text=hints[control.id]||(control.form?.id==='season-form'?seasonHints[control.name]:null);
   if(!text)continue;
   const label=control.closest('label');if(!label)continue;
   const hint=document.createElement('small');hint.className='field-guidance';hint.id=control.id+'-guidance';
   // Exclude helper text from the label name; expose it as the explicit description.
   hint.setAttribute('aria-hidden','true');hint.textContent=text;label.append(hint);
   control.setAttribute('aria-describedby',[control.getAttribute('aria-describedby'),hint.id].filter(Boolean).join(' '));
  }}
  function summary(form){
   const invalid=[...form.querySelectorAll('input,select,textarea')].filter(c=>c.willValidate&&!c.validity.valid);
   let box=form.querySelector('.validation-summary');
   if(!invalid.length){if(box)box.remove();return;}
   if(!box){box=document.createElement('div');box.className='validation-summary';box.setAttribute('role','alert');form.prepend(box);}
   const title=document.createElement('strong');title.textContent='Check these fields before saving';
   const list=document.createElement('ul');
   for(const control of invalid){
    control.setAttribute('aria-invalid','true');
    const label=control.labels?.[0];const name=label?[...label.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join(' ').trim():control.name||'Field';
    const li=document.createElement('li'),link=document.createElement('a');link.href='#'+control.id;
    link.textContent=(name||'Field')+': '+control.validationMessage;
    link.addEventListener('click',event=>{event.preventDefault();control.focus();});li.append(link);list.append(li);
   }
   box.replaceChildren(title,list);
  }
  for(const root of roots){
   root.addEventListener('invalid',event=>{if(event.target.form)queueMicrotask(()=>summary(event.target.form));},true);
   root.addEventListener('input',event=>{const c=event.target;if(c.validity?.valid)c.removeAttribute('aria-invalid');if(c.form?.querySelector('.validation-summary'))summary(c.form);});
   root.addEventListener('change',event=>{const c=event.target;if(c.validity?.valid)c.removeAttribute('aria-invalid');if(c.form?.querySelector('.validation-summary'))summary(c.form);});
   root.addEventListener('reset',event=>{event.target.querySelector('.validation-summary')?.remove();for(const c of event.target.querySelectorAll('[aria-invalid]'))c.removeAttribute('aria-invalid');},true);
   new MutationObserver(enhance).observe(root,{childList:true,subtree:true});
  }
  enhance();
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();
