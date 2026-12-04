import {expect, test, type Page} from '@playwright/test';
import {join} from 'node:path';

async function capture(page: Page, name: string) {
  if (process.env.DAY14_CAPTURE_DIR) {
    await page.screenshot({path: join(process.env.DAY14_CAPTURE_DIR, name), fullPage: true});
  }
}

async function openTicketForm(page: Page, title: string) {
  await page.goto('/');
  await page.getByLabel('Email', {exact: true}).fill('agent@example.test');
  await page.getByLabel('Password', {exact: true}).fill(process.env.AGENT_PASSWORD!);
  await page.getByRole('button', {name: 'Sign in', exact: true}).click();
  await page.getByRole('button', {name: 'New ticket', exact: true}).click();
  await page.getByLabel('Title (required)').fill(title);
  await page.getByLabel('Description (required)').fill('Fictional training VPN outage');
}

async function saveTicket(page: Page, title: string, category: string, priority: string) {
  await page.getByLabel('Requester (required)').selectOption({label: 'Anita Rao'});
  const saved = page.waitForResponse(r => r.url().endsWith('/tickets') && r.request().method() === 'POST');
  await page.getByRole('button', {name: 'Create ticket', exact: true}).click();
  const response = await saved;
  expect(response.ok()).toBe(true);
  const ticket = await response.json();
  expect(ticket).toMatchObject({title, category, priority});
  await expect(page.getByRole('heading', {name: title})).toBeVisible();
}

for (const action of ['accept', 'edit'] as const) {
  test('agent can ' + action + ' a controlled suggestion and save the ticket', async ({page}) => {
    const title = 'Fictional VPN outage ' + action;
    await openTicketForm(page, title);
    // Only the model result is controlled. The local API records the matching
    // audit event and handles review and ticket persistence.
    await page.route('**/ai/triage', async route => {
      const response = await route.fetch();
      const original = await response.json();
      await route.fulfill({response, json: {
        ...original, mode: 'suggestion', message: 'Review before applying.',
        suggestion: {category: 'network', priority: 'high', suggested_reply: 'I will investigate the connection.'},
      }});
    });
    await page.getByRole('button', {name: 'Suggest category & priority'}).click();
    await expect(page.getByLabel('Suggested reply (editable)')).toHaveValue('I will investigate the connection.');
    const priority = action === 'edit' ? 'medium' : 'high';
    if (action === 'edit') await page.getByLabel('Suggested priority').selectOption(priority);
    const recorded = page.waitForResponse(r => r.url().endsWith('/ai/decision') && r.request().method() === 'POST');
    await page.getByRole('button', {name: 'Apply reviewed suggestion'}).click();
    const response = await recorded;
    expect(response.ok()).toBe(true);
    expect(response.request().postDataJSON().action).toBe(action);
    await expect(page.getByLabel('Priority', {exact: true})).toHaveValue(priority);
    await expect(page.getByLabel('Category', {exact: true})).toHaveValue('network');
    await saveTicket(page, title, 'network', priority);
    await capture(page, `controlled-triage-${action}.png`);
  });
}

test('agent saves a manual ticket and sees chat fallback with the provider disabled', async ({page}) => {
  const title = 'Fictional manual VPN outage';
  await openTicketForm(page, title);
  await page.getByRole('button', {name: 'Suggest category & priority'}).click();
  await expect(page.getByRole('status')).toContainText('Continue with manual triage.');
  await page.getByLabel('Category', {exact: true}).selectOption('network');
  await page.getByLabel('Priority', {exact: true}).selectOption('high');
  await capture(page, 'manual-triage.png');
  await saveTicket(page, title, 'network', 'high');
  await page.getByRole('button', {name: 'AI chat', exact: true}).click();
  await page.getByLabel('Question').fill('What should I check when a VPN fails?');
  const chat = page.waitForResponse(r => r.url().endsWith('/chat') && r.request().method() === 'POST');
  await page.getByRole('button', {name: 'Send', exact: true}).click();
  expect((await chat).headers()['content-type']).toContain('text/plain');
  await expect(page.getByRole('status')).toContainText('Please continue with manual support.');
  await capture(page, 'fastapi-chat-fallback.png');
});
