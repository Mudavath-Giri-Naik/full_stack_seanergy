// Real Chromium session via Playwright. Usage (from frontend/): node ../scripts/capture_browser.mjs
// Needs AGENT_PASSWORD in env; never printed. Writes screenshot_08.png and evidence/cdp_debug_session.txt
import {chromium} from '@playwright/test';
import fs from 'node:fs';
const out=[];const log=(...a)=>{const s=a.join(' ');out.push(s);console.log(s)};
const browser=await chromium.launch();
// ---- Activity 1: CDP debugger session on /debug.html (no console.log used in the app) ----
{
 const page=await browser.newPage();const cdp=await page.context().newCDPSession(page);await cdp.send('Debugger.enable');
 const net=[];page.on('response',r=>{if(r.url().includes(':8017/debug/'))net.push(`${r.status()} ${r.request().method()} ${r.url()}`)});
 const src=await (await fetch('http://localhost:5173/src/debug.tsx')).text();const lines=src.split('\n');
 const ln=lines.findIndex(l=>/const key\s*=/.test(l));const col=lines[ln].search(/const key\s*=/);
 log(`# Breakpoint set on served /src/debug.tsx line ${ln+1}, column ${col} (the key calculation)`);
 await cdp.send('Debugger.setBreakpointByUrl',{urlRegex:'.*/src/debug\.tsx.*',lineNumber:ln,columnNumber:col});
 await page.goto('http://localhost:5173/debug.html');
 const paused=new Promise(r=>cdp.once('Debugger.paused',r));
 const click1=page.getByRole('button',{name:'Calculate SLA'}).click();
 const p=await paused;const f=p.callFrames[0];
 log('# PAUSED. call stack:');p.callFrames.slice(0,4).forEach((c,i)=>log(`  ${i}. ${c.functionName||'(anonymous)'}  line ${c.location.lineNumber+1}`));
 log('# scope chain:');for(const s of f.scopeChain.slice(0,3)){log(`  scope: ${s.type}`);if(s.type==='local'||s.type==='closure'){const props=await cdp.send('Runtime.getProperties',{objectId:s.object.objectId,ownProperties:true});for(const pr of props.result.slice(0,8))log(`     ${pr.name} = ${pr.value?.description??pr.value?.value??pr.value?.type}`)}}
 const ev=async e=>(await cdp.send('Debugger.evaluateOnCallFrame',{callFrameId:f.callFrameId,expression:e})).result.value;
 log('# watch (evaluated on paused frame): priority =',JSON.stringify(await ev('priority')),' broken =',await ev('broken'),' key candidate =',JSON.stringify(await ev('broken?priority.toUpperCase():priority.toLowerCase()')),' hours[key] =',await ev('hours[broken?priority.toUpperCase():priority.toLowerCase()]'));
 await cdp.send('Debugger.resume');await click1;await page.waitForTimeout(300);
 log('# result shown after resume with defect ON:',JSON.stringify(await page.locator('pre').innerText()),'(undefined => key HIGH is not in {high,medium,low})');
 await page.getByLabel('Enable isolated defect').uncheck();
 const paused2=new Promise(r=>cdp.once('Debugger.paused',r));const click2=page.getByRole('button',{name:'Calculate SLA'}).click();const p2=await paused2;
 const f2=p2.callFrames[0];log('# second pause, defect OFF: key =',JSON.stringify((await cdp.send('Debugger.evaluateOnCallFrame',{callFrameId:f2.callFrameId,expression:'priority.toLowerCase()'})).result.value));
 await cdp.send('Debugger.resume');await click2;await page.waitForTimeout(300);log('# result with defect OFF:',JSON.stringify(await page.locator('pre').innerText()));
 await cdp.send('Debugger.disable');
 await page.getByLabel('Enable isolated defect').check();await page.getByRole('button',{name:'Network request'}).click();await page.waitForTimeout(500);log('# network, defect ON  :',net.at(-1));
 await page.getByLabel('Enable isolated defect').uncheck();await page.getByRole('button',{name:'Network request'}).click();await page.waitForTimeout(500);log('# network, defect OFF :',net.at(-1));
 await page.close();
}
// ---- Activity 6: suggestion panel screenshot ----
{
 const page=await browser.newPage({viewport:{width:1100,height:1000}});
 await page.goto('http://localhost:5173/');await page.getByLabel('Email',{exact:true}).fill('agent@example.test');await page.getByLabel('Password',{exact:true}).fill(process.env.AGENT_PASSWORD);await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await page.getByRole('button',{name:'New ticket',exact:true}).click();await page.getByLabel('Title (required)').fill('VPN disconnect after update');await page.getByLabel('Description (required)').fill('VPN connection drops every few minutes');await page.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});await page.getByRole('button',{name:'Create ticket',exact:true}).click();
 await page.getByRole('button',{name:'Find similar tickets'}).click();
 const panel=page.locator('section').filter({has:page.getByRole('heading',{name:'Similar resolved tickets',exact:true})}).last();await panel.getByText(/Cosine similarity:/).first().waitFor({timeout:20000});
 await panel.scrollIntoViewIfNeeded();await page.screenshot({path:'../screenshots/screenshot_08.png'});log('# saved screenshots/screenshot_08.png');
}
await browser.close();fs.writeFileSync('../evidence/cdp_debug_session.txt',out.join('\n')+'\n');
