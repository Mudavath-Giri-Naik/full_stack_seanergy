import {chromium} from '@playwright/test';import fs from 'node:fs';
const sp=String.raw`C:\Users\yourg\AppData\Local\Temp\claude\bbf16ff0928322fa\f669f799-e9a6-489e-9ffe-692d34a0a8d3\scratchpad`;const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1800,height:900}})).newPage();
const pages=Array.from({length:19},(_,i)=>i+1);
for(let s=0;s<4;s++){const grp=pages.slice(s*6,s*6+6);
 const html='<body style="margin:0;background:#888;display:flex;flex-wrap:wrap;gap:8px;padding:8px">'+grp.map(n=>'<div style="color:#fff;font:14px sans-serif">p'+n+'<br><img style="display:block;width:580px" src="data:image/png;base64,'+fs.readFileSync(sp+'/page'+String(n).padStart(2,'0')+'.png').toString('base64')+'"></div>').join('')+'</body>';
 await p.setContent(html);await p.waitForTimeout(300);await p.screenshot({path:sp+'/sheet'+(s+1)+'.png',fullPage:true});}
await b.close();


