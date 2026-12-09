import {test,expect} from '@playwright/test';
test('agent reviews and overrides a schema-valid suggestion (controlled response)',async({page})=>{
 await page.goto('/'); await page.getByLabel('Email',{exact:true}).fill('agent@example.test'); await page.getByLabel('Password',{exact:true}).fill(process.env.AGENT_PASSWORD!); await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await page.getByRole('button',{name:'New ticket',exact:true}).click(); await page.getByLabel('Title (required)').fill('VPN failure'); await page.getByLabel('Description (required)').fill('Work blocked by VPN outage');
 await page.route('**/ai/triage',r=>r.fulfill({json:{mode:'suggestion',suggestion_id:'a'.repeat(32),suggestion:{category:'network',priority:'high',suggested_reply:'I will investigate the connection.'},message:'Review before applying.',metrics:{latency_ms:20,input_tokens:10,output_tokens:12}}}));
 await page.route('**/ai/decision',async r=>{expect(r.request().postDataJSON().action).toBe('edit');await r.fulfill({json:{saved:true}})});
 await page.getByRole('button',{name:'Suggest category & priority'}).click(); await page.getByLabel('Suggested priority').selectOption('medium'); await page.getByRole('button',{name:'Apply reviewed suggestion'}).click(); await expect(page.getByLabel('Priority',{exact:true})).toHaveValue('medium'); await expect(page.getByLabel('Category',{exact:true})).toHaveValue('network');
});
