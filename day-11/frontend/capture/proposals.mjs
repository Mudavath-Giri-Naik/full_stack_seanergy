import {chromium} from '@playwright/test';
const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:360,height:800}})).newPage();
await p.goto('http://localhost:5173/');await p.getByRole('button',{name:'React practice'}).click();await p.getByText('Rotate API keys').waitFor();
const dir='../evidence/before-after/';
await p.screenshot({path:dir+'proposal-B-wrapping-narrow.png',fullPage:true});
await p.addStyleTag({content:'.task-card{flex-wrap:nowrap;align-items:center}.task-title{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1 1 0}.filter-bar{flex-wrap:nowrap}.filter-count{white-space:nowrap}'});
await p.screenshot({path:dir+'proposal-A-compact-narrow.png',fullPage:true});
await b.close();
