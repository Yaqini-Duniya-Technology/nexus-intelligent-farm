'use strict';
(() => {
 const status=document.getElementById('connection-state');
 if(status){
  const update=()=>{const offline=navigator.onLine===false;status.textContent=offline?'Browser reports offline. Saving needs a network; keep this tab open.':'Browser connection available. This does not confirm server access or synchronisation.';status.dataset.state=offline?'offline':'available';};
  addEventListener('online',update);addEventListener('offline',update);update();
 }
 document.addEventListener('keydown',event=>{if(event.key==='Escape'){const open=document.querySelector('.mobile-more[open]');if(open){open.open=false;open.querySelector('summary').focus();}}});
})();
