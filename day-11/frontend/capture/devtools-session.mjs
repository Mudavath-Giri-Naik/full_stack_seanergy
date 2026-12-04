import {chromium} from '@playwright/test';
import fs from 'node:fs';
const F='../evidence/';const wait=async f=>{for(let i=0;i<240&&!fs.existsSync(F+f);i++) await new Promise(r=>setTimeout(r,500))};
const ctx=await chromium.launchPersistentContext(String.raw`C:\Users\yourg\AppData\Local\Temp\claude\bbf16ff0928322fa\f669f799-e9a6-489e-9ffe-692d34a0a8d3\scratchpad\chrome-profile2`,{channel:'chrome',chromiumSandbox:true,headless:false,viewport:null,args:['--auto-open-devtools-for-tabs','--window-position=0,0','--window-size=1500,840','--no-first-run','--no-default-browser-check']});
const p=ctx.pages()[0]||await ctx.newPage();
await p.goto('http://localhost:5173/');await p.bringToFront();
fs.writeFileSync(F+'devtools-ready.flag','1');
await wait('devtools-act.flag');
await p.reload();await p.getByRole('button',{name:'React practice'}).click();await p.getByText('Count:').waitFor();
await p.getByRole('button',{name:'Increment'}).click();
await p.getByLabel('Task title').fill('Verify CORS preflight');
await p.getByRole('button',{name:'Add task'}).click();
await p.getByText('Verify CORS preflight',{exact:true}).waitFor();
await p.waitForTimeout(800);
fs.writeFileSync(F+'devtools-ready2.flag','1');
await wait('devtools-done.flag');
await ctx.close();

