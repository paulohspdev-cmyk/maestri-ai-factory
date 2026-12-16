// Teste de navegador opcional para o piloto, Node + Playwright instalado.
const assert = require('node:assert/strict');
async function main() {
  const url = new URL(process.argv[2] || 'http://127.0.0.1:8000');
  if (url.protocol !== 'http:' || url.hostname !== '127.0.0.1' || url.username || url.password) {
    throw new Error('Teste somente contra servidor local HTTP 127.0.0.1 autorizado.');
  }
  const { chromium } = require('playwright');
  const browser = await chromium.launch({ headless: true });
  try {
    const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
    await context.route('**/*', route => {
      const u = new URL(route.request().url());
      if (u.protocol === 'http:' && u.hostname === '127.0.0.1' && u.port === url.port) return route.continue();
      return route.abort();
    });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(url.href);
    const input = page.getByTestId('task-input');
    const add = page.getByTestId('task-add');
    const items = page.getByTestId('task-item');
    assert.equal(await input.count(), 1);
    assert.equal(await page.getByRole('textbox', { name: /.+/ }).count(), 1, 'Entrada precisa de nome acessível');
    assert.equal(await add.count(), 1);
    assert.equal(await items.count(), 0, 'Contexto limpo deve começar vazio');
    if (await add.isEnabled()) await add.click();
    assert.equal(await items.count(), 0, 'Texto vazio não deve criar tarefa');
    await input.fill('Tarefa sintética de teste');
    await add.click();
    await items.first().waitFor({state:'visible'});
    assert.equal(await items.count(), 1);
    assert.match(await items.first().innerText(), /Tarefa sintética de teste/);
    await page.reload();
    await items.first().waitFor({state:'visible'});
    assert.equal(await items.count(), 1, 'Persistência após reload');
    assert.match(await items.first().innerText(), /Tarefa sintética de teste/);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true, 'Overflow horizontal');
    const remove = items.first().getByTestId('task-remove');
    await remove.click();
    await items.first().waitFor({state:'detached'});
    assert.equal(await items.count(), 0);
    assert.deepEqual(errors, [], 'Erros de JS inesperados');
    console.log('PASS: piloto R-01 a R-06 (UI, vazio, exclusão, persistência, mobile, rótulo básico).');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error('FAIL:', error.message); process.exitCode = 1; });
