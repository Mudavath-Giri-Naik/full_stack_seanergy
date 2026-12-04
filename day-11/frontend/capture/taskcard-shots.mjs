import {chromium} from '@playwright/test';
const [,, tag]=process.argv;
const out='../evidence/before-after/';
const b=await chromium.launch();
for (const [name,w,h] of [['narrow',360,800],['desktop',1100,800]]){
  const p=await (await b.newContext({viewport:{width:w,height:h}})).newPage();
  await p.goto('http://localhost:5173/');
  await p.getByRole('button',{name:'React practice'}).click();
  await p.getByText('Rotate API keys').waitFor();
  await p.screenshot({path:`${out}taskcard-${tag}-${name}.png`,fullPage:true});
  const ov=await p.evaluate(()=>({scrollW:document.documentElement.scrollWidth,clientW:document.documentElement.clientWidth}));
  console.log(name,JSON.stringify(ov));
}
await b.close();
