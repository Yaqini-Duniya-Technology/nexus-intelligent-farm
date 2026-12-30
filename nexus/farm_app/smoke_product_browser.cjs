'use strict';
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const fixture=JSON.parse(process.env.NEXUS_BROWSER_FIXTURE);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.NEXUS_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
 try{
  const context=await browser.newContext({viewport:{width:1440,height:1000}});
  const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(fixture.base);await page.getByRole('heading',{name:'Your farm. In digital form.'}).waitFor();
  await page.keyboard.press('Tab');assert.equal(await page.locator(':focus').innerText(),'Skip to content');
  assert.equal(await page.locator('.hero img').evaluate(i=>i.complete&&i.naturalWidth>0),true);
  if(process.env.NEXUS_SCREENSHOT_DIRECTORY)await page.screenshot({path:process.env.NEXUS_SCREENSHOT_DIRECTORY+'/nexus-desktop.png',fullPage:true});
  await page.getByRole('link',{name:'Features',exact:true}).click();
  await page.getByLabel('Find a capability').fill('vaccination');await page.getByRole('button',{name:'Search',exact:true}).click();
  await page.getByRole('link',{name:'Vaccination records',exact:true}).click();
  await page.getByRole('heading',{name:'Vaccination records',exact:true}).waitFor();
  assert.equal(await page.getByText('Upcoming',{exact:true}).count(),1);assert.equal(await page.getByText('Open protected workflow').count(),0);
  await page.goto(fixture.base+'/signin');await page.getByLabel('Username',{exact:true}).fill('demo-owner');await page.getByLabel('Password',{exact:true}).fill(fixture.password);
  await page.getByRole('button',{name:'Sign in to your workspace'}).click();await page.waitForURL('**/app');
  await page.getByLabel('Current farm').selectOption('1');await page.waitForFunction(()=>document.getElementById('field-count').textContent==='1');
  assert.equal(await page.locator('#observation-count').innerText(),'0');
  await page.getByRole('link',{name:'Open farm operations'}).click();await page.getByLabel('Assigned farm').selectOption('1');
  await page.locator('#observation-form').waitFor({state:'visible'});await page.locator('#field-id').selectOption('1');
  await page.locator('#note').fill('DEMO browser observation. Cause unknown.');await page.getByRole('button',{name:'Save observation and review task',exact:true}).click();
  await page.waitForFunction(()=>document.getElementById('observations').textContent.includes('DEMO browser observation.'));
  await page.goto(fixture.base+'/app');await page.getByLabel('Current farm').selectOption('1');await page.waitForFunction(()=>document.getElementById('observation-count').textContent==='1');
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
  assert.deepEqual(errors,[]);console.log('Browser acceptance passed: public directory, feature previews, login, scoped observation persistence, logout, keyboard skip link, images, 360/390/768 px layouts.');
  await context.close();
 }finally{await browser.close();}
})().catch(error=>{console.error(error.message);process.exitCode=1;});
