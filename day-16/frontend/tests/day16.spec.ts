import {test,expect} from '@playwright/test';
import {randomUUID} from 'node:crypto';
async function login(page:import('@playwright/test').Page,agent=true){
 await page.goto('/'); await page.getByLabel('Email',{exact:true}).fill(agent?'agent@example.test':'anita@example.test');
 await page.getByLabel('Password',{exact:true}).fill(process.env[agent?'AGENT_PASSWORD':'EMPLOYEE_PASSWORD']!);
 await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await expect(page.getByText(agent?'Support Agent | agent':'Anita Rao | employee')).toBeVisible();
}
test('create, update and close a ticket',async({page,request})=>{
 await login(page); const title='QA lifecycle '+randomUUID();
 await page.getByRole('button',{name:'New ticket',exact:true}).click();
 await page.getByLabel('Title (required)').fill(title);await page.getByLabel('Description (required)').fill('VPN connection requires review');
 await page.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});
 await page.getByRole('button',{name:'Create ticket',exact:true}).click();await expect(page.getByRole('heading',{name:title})).toBeVisible();
 // Fix: the status <select> also contains "In progress"/"Closed" options, so assert on the "Current status" <strong> only.
 const current=page.getByText(/Current status:/).locator('strong');
 for(const status of ['in_progress','closed']){await page.getByLabel('Change status').selectOption(status);await page.getByRole('button',{name:'Save status'}).click();await expect(current).toHaveText(status==='closed'?'Closed':'In progress');}
 await expect(page.getByText('Completed',{exact:true})).toBeVisible();
 // Verify the closed status is persisted in the backend, not only rendered in the UI.
 const id=Number((await page.getByRole('heading',{name:/^Ticket #\d+$/}).textContent())!.replace('Ticket #',''));
 const api=process.env.API_URL||'http://127.0.0.1:8000';
 const token=await request.post(api+'/token',{form:{username:'agent@example.test',password:process.env.AGENT_PASSWORD!}});expect(token.ok()).toBeTruthy();
 const saved=await request.get(`${api}/tickets/${id}`,{headers:{Authorization:'Bearer '+(await token.json()).access_token}});
 expect(saved.status()).toBe(200);expect((await saved.json()).status).toBe('closed');expect((await saved.json()).title).toBe(title);
});
test('employee ownership and sign out',async({page})=>{
 await login(page,false);await expect(page.getByText('Anita Rao: workstation access')).toBeVisible();await expect(page.getByText('Ravi Kumar: workstation access')).toHaveCount(0);
 await page.getByRole('button',{name:/Anita Rao: workstation access/}).click();await expect(page.getByLabel('Change status')).toHaveCount(0);
 await page.getByRole('button',{name:'Sign out'}).click();await expect(page.getByRole('heading',{name:'Sign in'})).toBeVisible();
});
test('triage manual fallback preserves human review',async({page})=>{
 await login(page);await page.getByRole('button',{name:'New ticket',exact:true}).click();await page.getByLabel('Title (required)').fill('VPN fallback');await page.getByLabel('Description (required)').fill('Cannot connect');
 await page.getByRole('button',{name:'Suggest category & priority'}).click();await expect(page.getByText('AI unavailable. Continue with manual triage.',{exact:true})).toBeVisible();
 await page.getByLabel('Suggested priority').selectOption('low');await page.getByLabel('Suggested reply (editable)').fill('I will investigate.');await page.getByRole('button',{name:'Apply reviewed suggestion'}).click();await expect(page.getByText('Review saved. No reply has been sent.')).toBeVisible();await expect(page.getByLabel('Priority',{exact:true})).toHaveValue('low');
});
