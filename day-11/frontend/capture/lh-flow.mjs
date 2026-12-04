import {startFlow} from 'lighthouse';
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const browser=await puppeteer.launch({executablePath:'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',headless:'new'});
const page=await browser.newPage();await page.setViewport({width:1280,height:900});
const flow=await startFlow(page,{name:'Day 11 accessibility flow',config:{extends:'lighthouse:default',settings:{onlyCategories:['accessibility']}}});
await flow.navigate('http://localhost:5173/',{name:'Ticket list'});
await page.locator('nav button ::-p-text(React practice)').click();await page.waitForSelector('#task-filter');await new Promise(r=>setTimeout(r,600));await flow.snapshot({name:'React practice (TaskCard + filter bar)'});
await page.locator('nav button ::-p-text(New ticket)').click();
await page.waitForSelector('#title');await new Promise(r=>setTimeout(r,500));
await flow.snapshot({name:'Create ticket form'});
// trigger validation then snapshot
await page.locator('form button ::-p-text(Create ticket)').click();await page.waitForSelector('[role=alert]');
await flow.snapshot({name:'Create ticket form with validation error'});
await page.type('#title','Lighthouse flow ticket');await page.type('#description','Created during Lighthouse accessibility flow.');
await page.select('#requester','1');
await page.locator('form button ::-p-text(Create ticket)').click();
await page.waitForSelector('#new-status');await new Promise(r=>setTimeout(r,800));
await flow.snapshot({name:'Ticket detail'});
const report=await flow.generateReport();fs.writeFileSync('../evidence/lighthouse-flow-final.html',report);
const fr=await flow.createFlowResult();
for(const s of fr.steps){console.log(s.name,'->',Math.round(s.lhr.categories.accessibility.score*100),Object.values(s.lhr.audits).filter(a=>a.score!==null&&a.score<1&&a.scoreDisplayMode!=='notApplicable'&&a.scoreDisplayMode!=='manual'&&a.scoreDisplayMode!=='informative').map(a=>a.id+':'+a.score).join(','))}
fs.writeFileSync('../evidence/lighthouse-flow-final.json',JSON.stringify(fr.steps.map(s=>({name:s.name,score:s.lhr.categories.accessibility.score,failed:Object.values(s.lhr.audits).filter(a=>a.score===0).map(a=>a.id)})),null,1));
await browser.close();

