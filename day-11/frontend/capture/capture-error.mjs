import {chromium} from '@playwright/test';
import {spawn} from 'node:child_process';
import fs from 'node:fs';
const E='../evidence/',S='../screenshots/';
const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:900,height:620}})).newPage();
await p.goto('http://localhost:5173/');
await p.getByRole('alert').waitFor();
console.log('error text:',await p.getByRole('alert').innerText());
await p.screenshot({path:S+'screenshot-04.png'});
// restore the practice API (same DB, same port)
const out=fs.openSync(E+'uvicorn-8010-restored.log','a');
const srv=spawn('../fs-api/.venv/Scripts/python.exe',['-m','uvicorn','day10.api:app','--host','localhost','--port','8010'],{cwd:'../fs-api',env:{...process.env,DATABASE_URL:'sqlite:///day11_screens.db'},detached:true,stdio:['ignore',out,out],windowsHide:true});srv.unref();
console.log('restarted server pid',srv.pid);
for(let i=0;i<30;i++){try{const r=await fetch('http://localhost:8010/tickets');if(r.ok){console.log('API back: GET /tickets',r.status);break}}catch{}await new Promise(r=>setTimeout(r,500))}
await p.getByRole('button',{name:'Retry'}).click();
await p.getByText('matching tickets').waitFor();
console.log('after Retry:',await p.getByText('matching tickets').innerText());
await p.screenshot({path:E+'04-recovered-after-retry.png'});
await b.close();
