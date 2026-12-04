import {chromium} from '@playwright/test';
const b=await chromium.launch();const out=[];
const p=await (await b.newContext({viewport:{width:1000,height:800}})).newPage();
await p.goto('http://localhost:5173/');await p.getByText('matching tickets').waitFor();
const seq=[];
for(let i=0;i<12;i++){await p.keyboard.press('Tab');seq.push(await p.evaluate(()=>{const e=document.activeElement;const cs=getComputedStyle(e);return `${e.tagName.toLowerCase()}:${(e.getAttribute('aria-label')||e.innerText||e.id||'').slice(0,28).replace(/\n/g,' ')} outline=${cs.outlineStyle} ${cs.outlineWidth}`}))}
out.push('Tab order on ticket list (first 12 stops, with computed focus outline):',...seq.map((s,i)=>` ${i+1}. ${s}`));
// keyboard-only: open filter via keyboard
await p.getByLabel('Priority',{exact:true}).focus();await p.keyboard.press('ArrowDown');await p.keyboard.press('ArrowDown');
out.push('Keyboard-only select change on Priority ->',await p.getByText('matching tickets').innerText());
// unlabeled controls per view
for(const v of ['Tickets','New ticket','React practice']){await p.getByRole('button',{name:v}).click();await p.waitForTimeout(500);
 const r=await p.evaluate(()=>[...document.querySelectorAll('input,select,textarea')].filter(e=>!(e.labels&&e.labels.length)&&!e.getAttribute('aria-label')).map(e=>e.outerHTML.slice(0,60)));
 const ov=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
 out.push(`View "${v}": form controls without label = ${r.length}`)}
// narrow overflow check on every view
const n=await (await b.newContext({viewport:{width:320,height:700}})).newPage();await n.goto('http://localhost:5173/');
for(const v of ['Tickets','New ticket','React practice']){await n.getByRole('button',{name:v}).click();await n.waitForTimeout(600);out.push(`320px width, view "${v}": horizontal overflow = ${await n.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth)}`)}
console.log(out.join('\n'));await b.close();
