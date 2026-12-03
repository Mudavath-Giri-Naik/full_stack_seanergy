// Real browser captures for screenshots 07-09. Run via local_env.py so passwords come from env.
// Screenshots are taken only after sign-in (the password field is unmounted by then).
import {chromium} from '@playwright/test';
const out = process.argv[2] || '../screenshots/raw';
const browser = await chromium.launch();
const page = await browser.newPage({viewport: {width: 1280, height: 900}});
async function signIn(email, key) {
  await page.goto('http://localhost:5173/');
  await page.getByLabel('Email', {exact: true}).fill(email);
  await page.getByLabel('Password', {exact: true}).fill(process.env[key]);
  await page.getByRole('button', {name: 'Sign in', exact: true}).click();
  await page.getByRole('region', {name: 'SLA dashboard'}).getByText('Overdue:').waitFor();
  await page.getByText(/matching tickets/).waitFor();
}
await signIn('agent@example.test', 'AGENT_PASSWORD');
await page.screenshot({path: `${out}/07_agent_dashboard.png`, fullPage: true});
await page.getByRole('button', {name: /SLA: VPN interruption/}).click();
await page.getByText('Overdue', {exact: true}).waitFor();
await page.screenshot({path: `${out}/08a_detail_before.png`, fullPage: true});
await page.getByLabel('Change status').selectOption('resolved');
await page.getByRole('button', {name: 'Save status'}).click();
await page.getByText('Completed', {exact: true}).waitFor();
await page.getByText('Status updated.').waitFor();
await page.screenshot({path: `${out}/08b_detail_after.png`, fullPage: true});
await page.getByRole('button', {name: 'Tickets', exact: true}).click();
await page.getByRole('region', {name: 'SLA dashboard'}).getByText('Overdue:').waitFor();
await page.getByText(/matching tickets/).waitFor();
await page.screenshot({path: `${out}/08c_dashboard_after.png`, fullPage: true});
await page.getByRole('button', {name: 'Sign out'}).click();
await signIn('anita@example.test', 'EMPLOYEE_PASSWORD');
await page.screenshot({path: `${out}/09_employee_dashboard.png`, fullPage: true});
await browser.close();
console.log('captured 07, 08a, 08b, 08c, 09');
