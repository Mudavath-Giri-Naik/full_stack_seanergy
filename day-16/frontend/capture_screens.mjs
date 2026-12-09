// Captures real browser states of the running local app for the Day 16 report.
// Run from day-16/frontend via: python ../scripts/local_env.py node capture_screens.mjs
// Screenshots are taken only after sign-in, so no password field content is captured; tokens are never rendered.
import {chromium} from '@playwright/test';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const out=path.resolve('../screenshots/raw');
const base='http://localhost:5173';
const browser=await chromium.launch();
async function session(email,pw){
  const page=await browser.newPage({viewport:{width:1280,height:900}});
  await page.goto(base);
  await page.getByLabel('Email',{exact:true}).fill(email);
  await page.getByLabel('Password',{exact:true}).fill(pw);
  await page.getByRole('button',{name:'Sign in',exact:true}).click();
  await page.getByRole('button',{name:'Sign out'}).waitFor();
  return page;
}
// 07: create -> in progress -> closed
const agent=await session('agent@example.test',process.env.AGENT_PASSWORD);
const title='Report lifecycle '+Date.now();
await agent.getByRole('button',{name:'New ticket',exact:true}).click();
await agent.getByLabel('Title (required)').fill(title);
await agent.getByLabel('Description (required)').fill('VPN connection requires review');
await agent.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});
await agent.getByRole('button',{name:'Create ticket',exact:true}).click();
await agent.getByRole('heading',{name:title}).waitFor();
const current=agent.getByText(/Current status:/).locator('strong');
await agent.screenshot({path:`${out}/07a_created.png`});
for(const [s,label,file] of [['in_progress','In progress','07b_in_progress'],['closed','Closed','07c_closed']]){
  await agent.getByLabel('Change status').selectOption(s);
  await agent.getByRole('button',{name:'Save status'}).click();
  await agent.waitForFunction(([l])=>[...document.querySelectorAll('strong')].some(e=>e.textContent===l),[label]);
  await agent.getByText('Status updated.').waitFor();
  await agent.screenshot({path:`${out}/${file}.png`});
}
console.log('07 lifecycle ticket title:',title,'| final status shown:',await current.textContent());
// 08b: triage manual fallback (provider disabled)
await agent.getByRole('button',{name:'New ticket',exact:true}).click();
await agent.getByLabel('Title (required)').fill('VPN fallback');
await agent.getByLabel('Description (required)').fill('Cannot connect');
await agent.getByRole('button',{name:'Suggest category & priority'}).click();
await agent.getByText('AI unavailable. Continue with manual triage.',{exact:true}).waitFor();
await agent.getByLabel('Suggested priority').selectOption('low');
await agent.getByLabel('Suggested reply (editable)').fill('I will investigate.');
await agent.getByRole('button',{name:'Apply reviewed suggestion'}).click();
await agent.getByText('Review saved. No reply has been sent.').waitFor();
await agent.screenshot({path:`${out}/08b_triage_fallback.png`,fullPage:true});
// 08a: employee isolation
const emp=await session('anita@example.test',process.env.EMPLOYEE_PASSWORD);
await emp.getByText('Anita Rao: workstation access').waitFor();
console.log('08 employee sees Ravi ticket count:',await emp.getByText('Ravi Kumar: workstation access').count());
await emp.screenshot({path:`${out}/08a_employee_list.png`});
await emp.getByRole('button',{name:/Anita Rao: workstation access/}).click();
await emp.getByText(/Current status:/).waitFor();
console.log('08 employee Change status controls:',await emp.getByLabel('Change status').count());
await emp.screenshot({path:`${out}/08c_employee_detail.png`});
// 09b: Playwright HTML report from the final three-run invocation
const rep=await browser.newPage({viewport:{width:1280,height:760}});
await rep.goto(pathToFileURL(path.resolve('../evidence/playwright-report-day16/index.html')).href);
await rep.getByText('create, update and close a ticket').first().waitFor();
await rep.screenshot({path:`${out}/09b_html_report.png`});
await browser.close();
