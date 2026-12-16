import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

test('v2 бүтэцтэй локатор', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const button = page.locator('form.auth-form button');
  await expect(button).toHaveCount(1);

  await test.step('Товчны class солигдоход локатор хэвээр ажиллана', async () => {
    await button.evaluate((element) => { element.className = 'restyled'; });
    await expect(button).toHaveCount(1);
  });
  await button.click();
});

test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const button = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(button).toHaveCount(1);
  await button.click();
});
