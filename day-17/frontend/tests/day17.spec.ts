import {test,expect} from '@playwright/test';
test('similar resolved ticket suggestions',async({page})=>{
 await page.goto('/');await page.getByLabel('Email',{exact:true}).fill('agent@example.test');await page.getByLabel('Password',{exact:true}).fill(process.env.AGENT_PASSWORD!);await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await page.getByRole('button',{name:'New ticket',exact:true}).click();await page.getByLabel('Title (required)').fill('VPN disconnect');await page.getByLabel('Description (required)').fill('VPN connection drops');await page.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});await page.getByRole('button',{name:'Create ticket',exact:true}).click();
 await page.getByRole('button',{name:'Find similar tickets'}).click();const panel=page.locator('section').filter({has:page.getByRole('heading',{name:'Similar resolved tickets',exact:true})}).last();await expect(panel.getByText(/Cosine similarity:/)).toHaveCount(3,{timeout:20000});await expect(panel.getByText(/VPN disconnect/)).toBeVisible();
});

async function openNewTicket(page:import('@playwright/test').Page,who:'agent'|'employee',title:string){
 const agent=who==='agent';
 await page.goto('/');await page.getByLabel('Email',{exact:true}).fill(agent?'agent@example.test':'anita@example.test');await page.getByLabel('Password',{exact:true}).fill(process.env[agent?'AGENT_PASSWORD':'EMPLOYEE_PASSWORD']!);await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await page.getByRole('button',{name:'New ticket',exact:true}).click();await page.getByLabel('Title (required)').fill(title);await page.getByLabel('Description (required)').fill('VPN connection drops every few minutes');await page.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});await page.getByRole('button',{name:'Create ticket',exact:true}).click();
 await expect(page.getByRole('heading',{name:title})).toBeVisible();
 return page.locator('section').filter({has:page.getByRole('heading',{name:'Similar resolved tickets',exact:true})}).last();
}
test('employee gets top three own resolved suggestions with similarity scores',async({page})=>{
 const title='Employee VPN issue '+Date.now();const panel=await openNewTicket(page,'employee',title);
 await panel.getByRole('button',{name:'Find similar tickets'}).click();
 await expect(panel.getByText(/Cosine similarity:/)).toHaveCount(3,{timeout:20000});
 await expect(panel.getByText(title)).toHaveCount(0); // current open ticket is never suggested
 await expect(panel.getByText(/Cosine similarity: -?[01]\.\d{3}/).first()).toBeVisible();
});
test('suggestion panel shows empty state and recoverable error state (mocked API responses)',async({page})=>{
 const panel=await openNewTicket(page,'agent','Mocked state ticket '+Date.now());
 await page.route('**/knowledge/similar',r=>r.fulfill({status:200,contentType:'application/json',body:JSON.stringify({items:[]})}));
 await panel.getByRole('button',{name:'Find similar tickets'}).click();await expect(panel.getByText('No resolved tickets found.')).toBeVisible();
 await page.unroute('**/knowledge/similar');
 await page.route('**/knowledge/similar',r=>r.fulfill({status:503,contentType:'application/json',body:JSON.stringify({detail:'Knowledge search unavailable; continue manually'})}));
 await panel.getByRole('button',{name:'Find similar tickets'}).click();await expect(panel.getByRole('alert')).toContainText(/unavailable/i);
 await expect(panel.getByRole('button',{name:'Find similar tickets'})).toBeEnabled();
});
