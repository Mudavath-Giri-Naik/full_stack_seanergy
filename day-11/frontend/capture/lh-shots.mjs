import {chromium} from '@playwright/test';
const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1100,height:900}})).newPage();
await p.goto('file:///E:/full_stack_seanergy/day-11/evidence/lighthouse-list-final.report.html');await p.waitForTimeout(1500);
await p.screenshot({path:'../evidence/lighthouse-list-report-view.png'});
const q=await (await b.newContext({viewport:{width:1300,height:900}})).newPage();
await q.goto('file:///E:/full_stack_seanergy/day-11/evidence/lighthouse-flow-final.html');await q.waitForTimeout(2500);
await q.screenshot({path:'../evidence/lighthouse-flow-report-view.png'});await b.close();
