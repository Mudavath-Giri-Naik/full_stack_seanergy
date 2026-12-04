import {test,expect} from '@playwright/test';
test('SLA dashboard, overdue detail and resolving a ticket',async({page})=>{
 const password=process.env.AGENT_PASSWORD;if(!password)throw new Error('Use local_env.py');
 await page.goto('/');await page.getByLabel('Email',{exact:true}).fill('agent@example.test');await page.getByLabel('Password',{exact:true}).fill(password);await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await expect(page.getByRole('region',{name:'SLA dashboard'})).toBeVisible();
 await page.getByLabel('Priority',{exact:true}).selectOption('high');
 await page.getByRole('button',{name:/SLA: VPN interruption/}).click();
 await expect(page.getByText('Overdue',{exact:true})).toBeVisible();await expect(page.locator('time')).toBeVisible();
 await page.getByLabel('Change status').selectOption('resolved');await page.getByRole('button',{name:'Save status'}).click();await expect(page.getByText('Completed',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Tickets',exact:true}).click();await expect(page.getByRole('region',{name:'SLA dashboard'})).toContainText('Overdue: 0');
});
test('SLA dashboard 30-second refresh keeps counts visible (no blank flicker)',async({page})=>{
 const password=process.env.AGENT_PASSWORD;if(!password)throw new Error('Use local_env.py');
 await page.clock.install();
 await page.goto('/');await page.getByLabel('Email',{exact:true}).fill('agent@example.test');await page.getByLabel('Password',{exact:true}).fill(password);await page.getByRole('button',{name:'Sign in',exact:true}).click();
 const region=page.getByRole('region',{name:'SLA dashboard'});await expect(region).toContainText('Total:');
 await page.evaluate(()=>{const el=document.querySelector('[aria-label="SLA dashboard"]')!;(window as any).__blank=false;new MutationObserver(()=>{if(!el.textContent?.includes('Total:'))(window as any).__blank=true}).observe(el,{subtree:true,childList:true,characterData:true})});
 const refreshed=page.waitForResponse(r=>r.url().endsWith('/tickets/sla-summary'));
 await page.clock.fastForward(30000);await refreshed;
 await expect(region).toContainText('Total:');
 expect(await page.evaluate(()=>(window as any).__blank)).toBe(false);
});
