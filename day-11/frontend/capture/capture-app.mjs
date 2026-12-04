import {chromium} from '@playwright/test';
import fs from 'node:fs';
const S='../screenshots/', E='../evidence/';
const log=[];
const b=await chromium.launch();
const ctx=await b.newContext({viewport:{width:1000,height:800},recordHar:{path:E+'network-app-states.har'}});
const p=await ctx.newPage();
p.on('response',r=>{const q=r.request();if(r.url().includes(':8010'))log.push(`${q.method()} ${r.url().replace('http://localhost:8010','')} -> ${r.status()}`)});
await p.goto('http://localhost:5173/');
// 01 counter + POST /tasks
await p.getByRole('button',{name:'React practice'}).click();
for(let i=0;i<3;i++) await p.getByRole('button',{name:'Increment'}).click();
for(const t of ['Review onboarding checklist','Update VPN documentation']){await p.getByLabel('Task title').fill(t);await p.getByRole('button',{name:'Add task'}).click();await p.getByText(t,{exact:true}).waitFor();}
await p.getByText('Count: 3').waitFor();
await p.screenshot({path:S+'screenshot-01.png',fullPage:true});
// 06 filters
await p.getByRole('button',{name:'Tickets'}).click();
await p.getByLabel('Status',{exact:true}).selectOption('open');
await p.getByLabel('Priority',{exact:true}).selectOption('high');
await p.getByText('2 matching tickets').waitFor();
await p.screenshot({path:S+'screenshot-06.png',fullPage:true});
// 07 validation, then valid submission
await p.getByRole('button',{name:'New ticket'}).click();
await p.getByRole('button',{name:'Create ticket',exact:true}).click();
await p.getByRole('alert').waitFor();
await p.screenshot({path:S+'screenshot-07.png',fullPage:true});
const title='Printer access after workstation update';
await p.getByLabel('Title (required)').fill(title);
await p.getByLabel('Description (required)').fill('Printer not visible after workstation update.');
await p.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});
await p.getByRole('button',{name:'Create ticket',exact:true}).click();
await p.getByRole('heading',{name:title}).waitFor();
await p.screenshot({path:E+'07-valid-submission-result.png',fullPage:true});
// 08 PATCH + POST comment
await p.getByLabel('Change status').selectOption('in_progress');
await p.getByRole('button',{name:'Save status'}).click();
await p.getByText('Current status: In progress').waitFor();
await p.getByLabel('Comment author').selectOption({label:'Ravi Kumar'});
await p.getByLabel('Comment',{exact:true}).fill('Checking printer configuration.');
await p.getByRole('button',{name:'Add comment'}).click();
await p.getByText('Checking printer configuration.',{exact:true}).waitFor();
await p.screenshot({path:S+'screenshot-08.png',fullPage:true});
await ctx.close();
// 03 loading + empty
const shot=async(setup,wait,file)=>{const c=await b.newContext({viewport:{width:640,height:520}});const q=await c.newPage();await setup(q);await q.goto('http://localhost:5173/',{waitUntil:'commit'});await wait(q);await q.screenshot({path:file});await c.close()};
await shot(q=>q.route('**/tickets?*',async r=>{await new Promise(x=>setTimeout(x,6000));await r.continue()}),q=>q.getByText('Loading').first().waitFor(),E+'03-loading.png');
await shot(q=>q.route('**/tickets?*',r=>r.fulfill({json:{items:[],total:0,offset:0,limit:5}})),q=>q.getByText('No tickets found.').waitFor(),E+'03-empty.png');
const img=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
const c=await b.newContext({viewport:{width:1320,height:600}});const q=await c.newPage();
await q.setContent(`<body style="margin:0;font:16px system-ui;background:#fff"><div style="display:flex;gap:16px;padding:12px"><figure style="margin:0"><figcaption style="font-weight:700;padding:6px 0">Loading state (GET /tickets delayed 6 s with Playwright route)</figcaption><img style="border:1px solid #888" src="${img(E+'03-loading.png')}"></figure><figure style="margin:0"><figcaption style="font-weight:700;padding:6px 0">Empty state (GET /tickets fulfilled with items: [], total: 0)</figcaption><img style="border:1px solid #888" src="${img(E+'03-empty.png')}"></figure></div></body>`);
await q.screenshot({path:S+'screenshot-03.png',fullPage:true});
await b.close();
fs.writeFileSync(E+'request-log-app-states.txt',log.join('\n'));
console.log(log.join('\n'));
