import {test,expect} from '@playwright/test';
test('similar resolved ticket suggestions',async({page})=>{
 await page.goto('/');await page.getByLabel('Email',{exact:true}).fill('agent@example.test');await page.getByLabel('Password',{exact:true}).fill(process.env.AGENT_PASSWORD!);await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await page.getByRole('button',{name:'New ticket',exact:true}).click();await page.getByLabel('Title (required)').fill('VPN disconnect');await page.getByLabel('Description (required)').fill('VPN connection drops');await page.getByLabel('Requester (required)').selectOption({label:'Anita Rao'});await page.getByRole('button',{name:'Create ticket',exact:true}).click();
 await page.getByRole('button',{name:'Find similar tickets'}).click();const panel=page.locator('section').filter({has:page.getByRole('heading',{name:'Similar resolved tickets',exact:true})}).last();await expect(panel.getByText(/Cosine similarity:/)).toHaveCount(3,{timeout:20000});await expect(panel.getByText(/VPN disconnect/)).toBeVisible();
});
