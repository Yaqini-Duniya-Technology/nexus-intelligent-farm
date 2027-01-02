'use strict';
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const fixture=JSON.parse(process.env.NEXUS_BROWSER_FIXTURE);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.NEXUS_CHROMIUM||undefined,headless:true,args:['--no-sandbox']});
 try{
  const context=await browser.newContext({viewport:{width:1440,height:1000}});
  const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(fixture.base);await page.getByRole('heading',{name:/Know your farm/}).waitFor();
  await page.keyboard.press('Tab');assert.equal(await page.locator(':focus').innerText(),'Skip to content');
  assert.equal(await page.locator('.reference-hero img').evaluate(i=>i.complete&&i.naturalWidth>0),true);
  if(process.env.NEXUS_SCREENSHOT_DIRECTORY)await page.screenshot({path:process.env.NEXUS_SCREENSHOT_DIRECTORY+'/nexus-desktop.png',fullPage:true});
  await page.locator('.nav-dropdown').first().locator('summary').click();await page.getByRole('link',{name:'All capabilities',exact:true}).click();
  await page.getByLabel('Find a capability').fill('vaccination');await page.getByRole('button',{name:'Search',exact:true}).click();
  await page.getByRole('link',{name:'Vaccination records',exact:true}).click();
  await page.getByRole('heading',{name:'Vaccination records',exact:true}).waitFor();
  assert.equal(await page.getByText('Upcoming',{exact:true}).count(),1);assert.equal(await page.getByText('Open protected workflow').count(),0);
  await page.goto(fixture.base+'/signin');await page.getByLabel('Username',{exact:true}).fill('demo-owner');await page.getByLabel('Password',{exact:true}).fill(fixture.password);
  await page.getByRole('button',{name:'Sign in to your workspace'}).click();await page.waitForURL('**/app');
  await page.getByLabel('Active farm').selectOption('1');await page.waitForFunction(()=>document.getElementById('field-count').textContent==='1');
  assert.equal(await page.locator('#observation-count').innerText(),'0');
  await page.getByRole('link',{name:'Open fields & observations →',exact:true}).click();await page.getByLabel('Assigned farm').selectOption('1');
  await page.locator('#observation-form').waitFor({state:'visible'});await page.locator('#field-id').selectOption('1');
  await page.locator('#note').fill('DEMO browser observation. Cause unknown.');await page.getByRole('button',{name:'Save observation and review task',exact:true}).click();
  await page.waitForFunction(()=>document.getElementById('observations').textContent.includes('DEMO browser observation.'));
  await page.goto(fixture.base+'/app');await page.getByLabel('Active farm').selectOption('1');await page.waitForFunction(()=>document.getElementById('observation-count').textContent==='1');
  await page.locator('.reference-dashboard a[href="/protected-resources"]').click();
  await page.locator('#resource-farm').selectOption('1');await page.locator('#resource-editor').waitFor({state:'visible'});
  await page.locator('#resource-source').selectOption('test');
  await page.waitForFunction(()=>document.getElementById('resource-scope').textContent.startsWith('Test records only'));
  await page.locator('#entry-field').selectOption('1');await page.locator('#resource-value-name').fill('DEMO browser sacks');
  await page.locator('#resource-value-unit').selectOption('piece');await page.locator('#resource-value-minimum').fill('2');
  await page.locator('#resource-value-storage').fill('DEMO store');await page.locator('#resource-value-notes').fill('DEMO browser fixture only');
  await page.locator('#entry-reason').fill('DEMO browser inventory test');await page.locator('#resource-save').click();
  await page.waitForFunction(()=>document.getElementById('resource-records').textContent.includes('DEMO browser sacks'));
  await page.locator('#entry-kind').selectOption('movement');await page.locator('#entry-field').selectOption('1');
  await page.locator('#resource-value-supply_id').selectOption({index:1});await page.locator('#resource-value-direction').selectOption('receipt');
  await page.locator('#resource-value-quantity').fill('5');await page.locator('#resource-value-occurred_at').fill('2020-01-01T12:00');
  await page.locator('#resource-value-reference').fill('DEMO browser receipt');await page.locator('#resource-value-notes').fill('DEMO counted five pieces');
  await page.locator('#entry-reason').fill('DEMO browser receipt test');await page.locator('#resource-save').click();
  await page.waitForFunction(()=>document.getElementById('resource-balances').textContent.includes('5 piece'));
  await page.locator('#resource-source').selectOption('actual');
  await page.waitForFunction(()=>document.getElementById('resource-scope').textContent.startsWith('Actual records only'));
  assert.equal(await page.locator('.resource-record').count(),0,'Test records must not appear in Actual');
  for(const width of [360,390,768]){
   await page.setViewportSize({width,height:844});
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,`Resource workspace overflow at ${width}`);
  }
  await page.setViewportSize({width:1440,height:1000});
  await page.goto(fixture.base+'/app');
  await page.getByRole('button',{name:'Sign out',exact:true}).click();await page.waitForURL('**/signin');
  const privateResult=await context.request.get(fixture.base+'/api/workspace');assert.equal(privateResult.status(),401);
  for(const width of [360,390,768]){
   await page.setViewportSize({width,height:844});
   for(const path of ['/','/signin','/features','/roadmap','/help','/farming/livestock']){
    await page.goto(fixture.base+path);assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,`${path} overflow at ${width}`);
   }
  }
  await page.setViewportSize({width:390,height:844});await page.goto(fixture.base);
  if(process.env.NEXUS_SCREENSHOT_DIRECTORY)await page.screenshot({path:process.env.NEXUS_SCREENSHOT_DIRECTORY+'/nexus-mobile.png',fullPage:true});
  assert.deepEqual(errors,[]);console.log('Browser acceptance passed: directory, previews, login, observation persistence, resource catalogue/receipt and Actual/Test separation, logout, skip link, images, 360/390/768 px public layouts.');
  await context.close();
 }finally{await browser.close();}
})().catch(error=>{console.error(error.message);process.exitCode=1;});
