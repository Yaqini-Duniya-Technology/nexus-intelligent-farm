'use strict';
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const base=process.env.NEXUS_PUBLIC_BROWSER_URL;
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
  const owner=await browser.newContext({viewport:{width:1440,height:1000}}),viewer=await browser.newContext();
  const page=await owner.newPage(),review=await viewer.newPage(),errors=[];
  page.on('pageerror',error=>errors.push(error.message));review.on('pageerror',error=>errors.push(error.message));
  async function start(p,role){await p.goto(base+'/demo?role='+role);assert.equal(await p.locator('#demo-role').inputValue(),role,'Role entry must be preselected');await p.locator('#demo-fictional').check();await p.getByRole('button',{name:'Start Live Demo'}).click();await p.waitForURL('**/app');}
  for(const width of [360,390,768,1440]){await page.setViewportSize({width,height:900});for(const path of ['/','/demo','/farming/crops','/farming/livestock','/farming/mixed','/features','/roadmap','/help','/help?topic=observation','/getting-started','/evaluator']){await page.goto(base+path);assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,path+' overflow at '+width);if(path.startsWith('/farming/')){const box=await page.locator('.solution-hero img').evaluate(i=>({w:i.getBoundingClientRect().width,h:i.getBoundingClientRect().height}));assert.ok(Math.abs(box.w/box.h-1.5)<0.02,'Solution image ratio '+path+' '+width);}}}
  const artwork=new Set();
  for(const path of ['/','/features','/roadmap']){await page.goto(base+path);const sources=await page.locator('main img').evaluateAll(imgs=>imgs.map(i=>i.getAttribute('src').replace('-small.webp','.webp')));for(const src of sources){assert.equal(artwork.has(src),false,'Artwork repeated across homepage, features or roadmap: '+src);artwork.add(src);}}
  const artworkDigests=new Set();for(const src of artwork){const image=await owner.request.get(base+src);assert.equal(image.status(),200);const digest=require('node:crypto').createHash('sha256').update(await image.body()).digest('hex');assert.equal(artworkDigests.has(digest),false,'Same image bytes reused under different filenames');artworkDigests.add(digest);}
  for(const [path,selector,count] of [['/features','.visual-category img',6],['/roadmap','.roadmap-stage img',4]]){await page.goto(base+path);assert.equal(await page.locator(selector).count(),count);for(const image of await page.locator(selector).all()){await image.scrollIntoViewIfNeeded();await image.evaluate(i=>i.decode());assert.ok(await image.evaluate(i=>i.naturalWidth>0),'Illustration must load');}}
  await page.goto(base+'/help');await page.getByLabel('Search practical guides',{exact:true}).fill('inspection');await page.getByRole('button',{name:'Find guidance',exact:true}).click();assert.ok(await page.locator('.guide-result').count()>0);await page.goto(base+'/help?topic=observation');await page.getByRole('heading',{name:'What to enter',exact:true}).waitFor();
  await page.goto(base);assert.equal(await page.locator('.demo-banner').isVisible(),true);
  await start(page,'owner');await page.locator('#dashboard-farm').selectOption('1');await page.waitForFunction(()=>document.getElementById('field-count').textContent==='2');
  assert.equal(await page.locator('#farm-identity-fields article').count(),2,'Overview must use the two stored field records');
  assert.ok((await page.locator('#farm-identity').innerText()).includes('not a map'));
  await page.evaluate(()=>document.fonts.ready);assert.equal(await page.evaluate(()=>document.fonts.check('16px Manrope')),true,'Local typeface should load');
  await owner.setOffline(true);await page.waitForFunction(()=>document.getElementById('connection-state').dataset.state==='offline');
  assert.ok((await page.locator('#connection-state').innerText()).includes('Saving needs a network'));await owner.setOffline(false);
  await page.route('**/api/workspace?farm_id=1',route=>route.abort());await page.locator('#dashboard-refresh').click();await page.locator('#dashboard-retry').waitFor({state:'visible'});
  await page.unroute('**/api/workspace?farm_id=1');await page.locator('#dashboard-retry').click();await page.waitForFunction(()=>document.getElementById('field-count').textContent==='2');
  await page.setViewportSize({width:390,height:844});assert.equal(await page.locator('.mobile-nav').isVisible(),true);await page.locator('.mobile-more summary').click();assert.equal(await page.locator('.mobile-more[open]').count(),1);await page.keyboard.press('Escape');assert.equal(await page.locator('.mobile-more[open]').count(),0);await page.setViewportSize({width:1440,height:1000});
  await page.goto(base+'/workspace');await page.locator('#farm').selectOption('1');await page.locator('#observation-form').waitFor({state:'visible'});
  await page.locator('#note').fill('DEMO guidance browser observation. Cause unknown. <b>Literal text</b>');
  let unexpectedSaves=0;const watch=r=>{if(r.method()==='POST'&&r.url().endsWith('/api/workspace'))unexpectedSaves++;};page.on('request',watch);
  await page.getByRole('button',{name:'Save observation and review task',exact:true}).click();
  await page.locator('#observation-form .validation-summary').waitFor({state:'visible'});
  assert.equal(unexpectedSaves,0,'Invalid form must not send a save');assert.equal(await page.locator('#note').inputValue(),'DEMO guidance browser observation. Cause unknown. <b>Literal text</b>');
  assert.ok(await page.locator('#note').getAttribute('aria-describedby'),'Observation guidance must be described');
  await page.locator('#field-id').selectOption('1');await page.getByRole('button',{name:'Save observation and review task',exact:true}).click();
  await page.waitForFunction(()=>document.getElementById('observations').textContent.includes('DEMO guidance browser observation. Cause unknown. <b>Literal text</b>'));page.off('request',watch);assert.equal(await page.locator('#observations b').count(),0,'Saved notes must render as literal text');assert.ok(await page.locator('#tasks .record-state[data-state=pending]').count()>0,'Record status must be explicit');
  const mine=await (await owner.request.get(base+'/api/session')).json();
  const write=await owner.request.post(base+'/api/workspace',{headers:{Origin:base,'X-Nexus-CSRF':mine.csrf},data:{operation:'observation',farm_id:1,field_id:1,note:'DEMO BROWSER PRIVATE SESSION MARKER'}});assert.equal(write.status(),200);
  await start(review,'viewer');await review.locator('#first-visit-panel summary').click();assert.equal(await review.locator('#first-visit-panel').getAttribute('data-mode'),'viewer');assert.ok((await review.locator('#first-visit-panel').innerText()).includes('cannot save or correct records'));
  const other=await (await viewer.request.get(base+'/api/session')).json();
  const data=await (await viewer.request.get(base+'/api/workspace?farm_id=1')).json();
  assert.equal(JSON.stringify(data).includes('DEMO BROWSER PRIVATE SESSION MARKER'),false,'Separate browser sessions must not share visitor records');
  assert.equal((await viewer.request.post(base+'/api/workspace',{headers:{Origin:base,'X-Nexus-CSRF':other.csrf},data:{operation:'observation',farm_id:1,field_id:1,note:'DEMO forbidden viewer write'}})).status(),403);
  assert.equal((await owner.request.get(base+'/api/workspace?farm_id=2')).status(),403);
  assert.equal((await owner.request.get(base+'/admin')).status(),404);
  await page.goto(base+'/livestock');await page.locator('#livestock-farm').selectOption('1');await page.locator('#livestock-editors').waitFor({state:'visible'});
  const herd=page.locator('form[data-kind=group]');await herd.locator('[name=name]').fill('DEMO browser goat herd');await herd.locator('[name=species]').selectOption('goat');await herd.getByRole('button',{name:'Save group',exact:true}).click();await page.waitForFunction(()=>document.getElementById('livestock-groups').textContent.includes('DEMO browser goat herd'));
  const animal=page.locator('form[data-kind=animal]');await animal.locator('[name=identifier]').fill('DEMO-BROWSER-GOAT');await animal.locator('[name=species]').selectOption('goat');await animal.locator('[name=group_id]').selectOption('2');await animal.getByRole('button',{name:'Save animal',exact:true}).click();await page.waitForFunction(()=>document.getElementById('livestock-animals').textContent.includes('DEMO-BROWSER-GOAT'));
  const care=page.locator('form[data-kind=care]');await care.locator('[name=target]').selectOption('animal:2');await care.locator('[name=note]').fill('DEMO browser care report <b>literal</b>. No diagnosis.');await care.getByRole('button',{name:'Save care observation',exact:true}).click();await page.waitForFunction(()=>document.getElementById('livestock-care').textContent.includes('DEMO browser care report'));assert.equal(await page.locator('#livestock-care b').count(),0);
  for(const width of [360,390,768,1440]){await page.setViewportSize({width,height:900});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,'Populated livestock forms overflow at '+width);}
  await review.goto(base+'/livestock');await review.locator('#livestock-farm').selectOption('1');await review.waitForFunction(()=>document.getElementById('livestock-scope').textContent.includes('Viewer: read only'));assert.equal(await review.locator('#livestock-editors').isVisible(),false);assert.equal((await review.locator('#livestock-groups').innerText()).includes('DEMO browser goat herd'),false);
  assert.equal((await viewer.request.post(base+'/api/livestock',{headers:{Origin:base,'X-Nexus-CSRF':other.csrf},data:{farm_id:1,source:'actual',kind:'group',request_id:'demo-forbidden-livestock',values:{name:'DEMO forbidden',species:'goat',group_type:'herd'}}})).status(),403);
  await page.goto(base+'/protected-resources');await page.locator('#resource-farm').selectOption('1');await page.locator('#resource-editor').waitFor({state:'visible'});
  await page.waitForFunction(()=>document.getElementById('resource-balances').textContent.includes('20 piece'));
  assert.equal(await page.locator('#entry-kind').inputValue(),'supply','Default workflow must not depend on JSON object key ordering');
  await page.locator('#resource-source').selectOption('test');await page.waitForFunction(()=>document.getElementById('resource-scope').textContent.startsWith('Test records only'));
  await page.locator('#entry-field').selectOption('1');await page.locator('#resource-value-name').fill('DEMO public browser supply');await page.locator('#resource-value-unit').selectOption('piece');
  await page.locator('#resource-value-storage').fill('DEMO store');await page.locator('#resource-value-notes').fill('DEMO fictional browser check');await page.locator('#entry-reason').fill('DEMO sample only');await page.locator('#resource-save').click();
  await page.waitForFunction(()=>document.getElementById('resource-records').textContent.includes('DEMO public browser supply'));
  await review.goto(base+'/protected-resources');await review.locator('#resource-farm').selectOption('1');await review.waitForFunction(()=>document.getElementById('resource-scope').textContent.includes('Viewer: read only'));assert.equal(await review.locator('#resource-editor').isVisible(),false);
  for(const width of [360,390,768]){await page.setViewportSize({width,height:844});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,'Public resource overflow at '+width);}
  for(const path of ['/workspace','/field-inspections','/protected-seasons','/livestock']){await page.goto(base+path);assert.equal(await page.locator('.farm-sidebar a[aria-current=page]').count(),1,'Active shared navigation '+path);for(const width of [360,390,768,1440]){await page.setViewportSize({width,height:900});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,path+' overflow '+width);}}
  await page.goto(base+'/app');for(const width of [360,390,768,1440]){await page.setViewportSize({width,height:900});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,'Dashboard overflow at '+width+' '+JSON.stringify(await page.locator('body *').evaluateAll(nodes=>nodes.filter(n=>n.getBoundingClientRect().right>innerWidth+1).map(n=>({tag:n.tagName,cls:n.className,right:n.getBoundingClientRect().right})).slice(0,12))));}
  await page.getByRole('button',{name:'Sign out',exact:true}).click();await page.waitForURL('**/signin');assert.equal((await owner.request.get(base+'/api/workspace')).status(),401);
  await viewer.request.post(base+'/api/logout',{headers:{Origin:base,'X-Nexus-CSRF':other.csrf},data:{}});
  const livestockVisitor=await browser.newContext(),livestockPage=await livestockVisitor.newPage();await livestockPage.goto(base+'/demo?workspace=livestock');await livestockPage.locator('#demo-fictional').check();await livestockPage.getByRole('button',{name:'Start Live Demo'}).click();await livestockPage.waitForURL('**/livestock');await livestockPage.locator('#livestock-farm').selectOption('1');await livestockPage.waitForFunction(()=>document.getElementById('livestock-animals').textContent.includes('DEMO-GOAT-001'));const livestockSession=await (await livestockVisitor.request.get(base+'/api/session')).json();await livestockVisitor.request.post(base+'/api/logout',{headers:{Origin:base,'X-Nexus-CSRF':livestockSession.csrf},data:{}});await livestockVisitor.close();
  assert.deepEqual(errors,[]);await owner.close();await viewer.close();
  console.log('Public demo browser passed: isolated owner/viewer sessions, record persistence, denied viewer/cross-farm/admin access, real resource save, 360/390/768 px layouts and logout.');
 }finally{await browser.close();}
})().catch(error=>{console.error(error.message);process.exitCode=1;});

