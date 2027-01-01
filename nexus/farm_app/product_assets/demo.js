'use strict';
(()=>{
 const form=document.getElementById('public-demo-start');if(!form)return;
 form.addEventListener('submit',async event=>{
  event.preventDefault();const button=form.querySelector('button'),message=document.getElementById('demo-message');button.disabled=true;message.textContent='Preparing your isolated sample farm…';
  try{
   let csrf='';const session=await fetch('/api/session',{cache:'no-store'});if(session.ok)csrf=(await session.json()).csrf;
   const response=await fetch('/api/demo/start',{method:'POST',cache:'no-store',headers:{'Content-Type':'application/json',...(csrf?{'X-Nexus-CSRF':csrf}:{})},body:JSON.stringify({role:document.getElementById('demo-role').value,fictional_only:document.getElementById('demo-fictional').checked,workspace:form.dataset.workspace||'crop'})});
   const value=await response.json();if(!response.ok)throw Error(value.error||'Could not prepare the demo. Please retry.');location.assign(['/livestock','/livestock-intelligence'].includes(value.next)?value.next:'/app');
  }catch(error){message.textContent=error.message;button.disabled=false;}
 });
})();
