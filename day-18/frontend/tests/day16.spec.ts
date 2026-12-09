import {test,expect} from '@playwright/test';
import {randomUUID} from 'node:crypto';
async function login(page:import('@playwright/test').Page,agent=true){
 await page.goto('/'); await page.getByLabel('Email',{exact:true}).fill(agent?'agent@example.test':'anita@example.test');
 await page.getByLabel('Password',{exact:true}).fill(process.env[agent?'AGENT_PASSWORD':'EMPLOYEE_PASSWORD']!);
 await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await expect(page.getByText(agent?'Support Agent | agent':'Anita Rao | employee')).toBeVisible();
}
test('create, update and close a ticket',async({page})=>{
 await login(page); const title='QA lifecycle '+randomUUID();
 await page.getByRole('button',{name:'New ticket',exact:true}).click();
 await page.getByLabel('Title (required)').fill(title);await page.getByLabel('Description (required)').fill('VPN connection requires review');
 await page.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});
 await page.getByRole('button',{name:'Create ticket',exact:true}).click();await expect(page.getByRole('heading',{name:title})).toBeVisible();
 for(const status of ['in_progress','closed']){await page.getByLabel('Change status').selectOption(status);await page.getByRole('button',{name:'Save status'}).click();await expect(page.locator('p').filter({hasText:'Current status:'}).locator('strong')).toHaveText(status==='closed'?'Closed':'In progress');}
 await expect(page.getByText('Completed',{exact:true})).toBeVisible();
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
