import {test,expect} from '@playwright/test';
const employee = 'anita@example.test';
const agent = 'agent@example.test';
const employeePassword = process.env.EMPLOYEE_PASSWORD;
const agentPassword = process.env.AGENT_PASSWORD;
if (!employeePassword || !agentPassword) throw new Error('Set seeded training passwords in environment before running browser tests.');
async function login(page:import('@playwright/test').Page,email:string,password:string){
 await page.goto('/');
 await page.getByLabel('Email',{exact:true}).fill(email);
 await page.getByLabel('Password',{exact:true}).fill(password);
 await page.getByRole('button',{name:'Sign in',exact:true}).click();
}
test('invalid credentials are rejected; employee sees only own tickets',async({page})=>{
 await login(page,employee,'not-the-password');
 await expect(page.getByRole('alert')).toContainText('Invalid credentials');
 await page.getByLabel('Password',{exact:true}).fill(employeePassword!);
 await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await expect(page.getByText('Anita Rao | employee')).toBeVisible();
 await expect(page.getByText('Anita Rao: workstation access')).toBeVisible();
 await expect(page.getByText('Ravi Kumar: workstation access')).toHaveCount(0);
 await page.getByRole('button',{name:/Anita Rao: workstation access/}).click();
 await expect(page.getByLabel('Change status')).toHaveCount(0);
 await page.getByRole('button',{name:'Sign out'}).click();
 await expect(page.getByRole('heading',{name:'Sign in'})).toBeVisible();
});
test('agent can see both employee tickets and change status',async({page})=>{
 await login(page,agent,agentPassword!);
 await expect(page.getByText('Support Agent | agent')).toBeVisible();
 await expect(page.getByText('Anita Rao: workstation access')).toBeVisible();
 await expect(page.getByText('Ravi Kumar: workstation access')).toBeVisible();
 await page.getByRole('button',{name:/Ravi Kumar: workstation access/}).click();
 await expect(page.getByLabel('Change status')).toBeVisible();
 const current=await page.getByLabel('Change status').inputValue();
 const next=current==='resolved'?'in_progress':'resolved';
 await page.getByLabel('Change status').selectOption(next);
 await page.getByRole('button',{name:'Save status'}).click();
 await expect(page.getByText('Status updated.')).toBeVisible();
});
