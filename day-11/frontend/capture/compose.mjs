import {chromium} from '@playwright/test';
import fs from 'node:fs';
const E='../evidence/',S='../screenshots/';
const img=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
const b=await chromium.launch();
async function compose(html,w,out){const c=await b.newContext({viewport:{width:w,height:400}});const p=await c.newPage();await p.setContent(`<body style="margin:0;background:#fff;font:700 18px system-ui;color:#000">${html}</body>`);await p.waitForTimeout(300);await p.screenshot({path:out,fullPage:true});await c.close()}
// crop a region [x0,x1)x[y0,y1) of a real capture; no scaling, no editing of pixels
const crop=(f,y0,y1,x0=0,x1=1859)=>`<div style="width:${x1-x0}px;height:${y1-y0}px;overflow:hidden;border:2px solid #444;box-sizing:content-box"><img src="${img(f)}" style="display:block;margin-top:-${y0}px;margin-left:-${x0}px"></div>`;
const cap=t=>`<div style="padding:8px 4px">${t}</div>`;
// 02 - real DevTools captures, columns Name/Status/Type/Initiator only (x 0-1100)
await compose(
 cap('Chrome DevTools - Network (filter "8010", All): two OPTIONS preflights (type preflight, 200), GET 200, POST /tasks 201')+
 crop(E+'devtools-try6.png',0,110,0,1100)+crop(E+'devtools-try6.png',300,745,0,1100)+
 cap('Headers of the selected POST http://localhost:8010/tasks: 201 Created; Access-Control-Allow-Origin: http://localhost:5173')+
 crop(E+'devtools-post-headers.png',500,935,0,1100),1110,S+'screenshot-02.png');
// 03 - two real captures stacked vertically for readability
await compose(
 cap('Loading state - GET /tickets delayed 6 s with a Playwright route')+crop(E+'03-loading.png',0,500,0,640)+
 cap('Empty state - GET /tickets fulfilled with items: [], total: 0')+crop(E+'03-empty.png',0,540,0,640),660,S+'screenshot-03.png');
// 05 - real before and after captures side by side
const L=(f,t)=>`<figure style="margin:0 12px"><figcaption style="padding:8px 0">${t}</figcaption><img src="${img(f)}" style="border:2px solid #444;display:block"></figure>`;
await compose(`<div style="display:flex;align-items:flex-start;padding:10px;gap:20px">${L(E+'before-after/taskcard-before-narrow.png','BEFORE (360 px): bare select, no result count; pill squeezed beside long titles')}${L(E+'before-after/taskcard-after-narrow.png','AFTER (360 px): labelled filter bar with live count; wrapping TaskCard')}</div>`,900,S+'screenshot-05.png');
// 09 - real Lighthouse report views (list gauge + user-flow summary table)
await compose(`${cap('Lighthouse CLI accessibility report - ticket list http://localhost:5173/ : score 100')}${crop(E+'lighthouse-list-report-view.png',0,330,200,900)}${cap('Lighthouse user-flow report - list, React practice, create form, create form with validation error, ticket detail')}${crop(E+'lighthouse-flow-report-view.png',90,850,420,1180)}`,770,S+'screenshot-09.png');
await b.close();
