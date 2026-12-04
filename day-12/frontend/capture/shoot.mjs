import {chromium} from '@playwright/test';
const b=await chromium.launch();
for(const n of ['s01','s03','s04','s07','s08','s09','s10','s11']){
 const p=await (await b.newContext({viewport:{width:1400,height:100}})).newPage();
 await p.goto('file:///E:/full_stack_seanergy/day-12/scratch_caps/'+n+'.html');
 await p.locator('body').screenshot({path:'../scratch_caps/'+n+'.png',fullPage:false});
}
await b.close();
