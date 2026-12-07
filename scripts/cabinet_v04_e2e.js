// Браузерный E2E: два независимых контекста Chrome (manager / founder). Запуск: node cabinet_v04_e2e.js <port> <cookies.json>
const puppeteer = require('puppeteer-core'), fs = require('fs');
const [port, cj] = [process.argv[2], process.argv[3]]; const cookies = JSON.parse(fs.readFileSync(cj));
const B = 'http://127.0.0.1:' + port, URL = B + '/cabinet/project/VC-991', res = [];
const ok = (n, c, extra = '') => { res.push([n, !!c]); console.log((c ? 'PASS ' : 'FAIL ') + n + ' ' + extra); };
(async () => {
  const br = await puppeteer.launch({ protocolTimeout: 20000, executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox'] });
  const mk = async (role) => { const ctx = await br.createBrowserContext(); const p = await ctx.newPage();
    await p.setCookie({ name: 'session', value: cookies[role], url: B, httpOnly: true, secure: true, sameSite: 'Lax' });
    await p.goto(URL); return { ctx, p }; };
  const M = await mk('fund_staff'), F = await mk('founder');
  ok('manager sees manager UI', await M.p.$('#new-question') !== null);
  ok('founder has no compose form / no switcher', await F.p.$('#new-question') === null && await F.p.$('#role-founder') === null);
  await M.p.type('#q-text', 'Кому принадлежат права на технологию?'); await M.p.select('#q-category', 'Патенты / ИС');
  await M.p.click('#new-question button[type=submit]'); await M.p.waitForSelector('article.q');
  await F.p.reload(); await F.p.waitForSelector('article.q[data-status=waiting]');
  ok('F5 founder sees server question', true);
  await F.p.type('textarea[name=answer]', 'Черновик ответа'); await new Promise(r => setTimeout(r, 200));
  await F.p.reload(); await F.p.waitForSelector('textarea[name=answer]');
  ok('draft survives F5', await F.p.$eval('textarea[name=answer]', e => e.value) === 'Черновик ответа');
  // конфликт: второй таб того же основателя отвечает первым
  const F2 = await F.ctx.newPage(); await F2.goto(URL); await F2.waitForSelector('textarea[name=answer]');
  await F2.$eval('textarea[name=answer]', e => e.value = 'Ответ из другого таба'); await F2.type('textarea[name=answer]', '!');
  await F2.click('form[data-answer] button[type=submit]'); await F2.waitForSelector('article.q[data-status=review]'); await F2.close(); await F.p.bringToFront();
  await F.p.type('textarea[name=answer]', ' + правка'); await F.p.click('form[data-answer] button[type=submit]');
  await F.p.waitForFunction(() => document.getElementById('q-feedback').textContent.includes('уже изменён'));
  ok('stale submit -> 409 message', true);
  ok('draft kept after 409', (await F.p.evaluate(() => Object.keys(localStorage).filter(k => k.startsWith('nocvela.cabinet.v04:')).length)) === 1);
  await M.p.bringToFront(); await M.p.reload(); await M.p.waitForSelector('article.q[data-status=review]');
  await M.p.click('[data-accept]'); await M.p.waitForSelector('article.q[data-status=closed]');
  ok('manager accepted', true);
  await F.p.bringToFront(); await F.p.reload(); await F.p.waitForSelector('article.q[data-status=closed]');
  ok('founder sees closed after F5', true);
  // выход очищает черновики аккаунта
  const uid = await F.p.evaluate(() => JSON.parse(document.getElementById('srv').textContent).user);
  await F.p.evaluate((u) => { localStorage.setItem('nocvela.cabinet.v04:org-e2e:' + u + ':VC-991:7', '{}'); localStorage.setItem('nocvela.cabinet.v04:org-e2e:9999:VC-991:1', '{}'); }, uid);
  await Promise.all([F.p.waitForNavigation().catch(() => {}), F.p.click('#logout-form button')]);
  await F.p.goto(B + '/health');
  const left = await F.p.evaluate((u) => Object.keys(localStorage).filter(k => k.startsWith('nocvela.cabinet.v04:org-e2e:' + u + ':')).length, uid);
  ok('logout cleared account drafts', left === 0, 'left=' + left);
  await br.close();
  const bad = res.filter(r => !r[1]); console.log('RESULT', res.length - bad.length + '/' + res.length); process.exit(bad.length ? 1 : 0);
})().catch(e => { console.error('ERR', e.message); process.exit(2); });
