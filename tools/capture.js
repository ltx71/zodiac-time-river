/* 使用 Edge DevTools Protocol 生成整页/移动端截图与前端错误报告。
   运行：node tools/capture.js
   作者：罗天祥 */
'use strict';

const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

const ROOT = path.resolve(__dirname, '..');
const PREVIEW = path.join(ROOT, 'preview');
const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const PORT = 9333;
const PROFILE = path.join(PREVIEW, 'edge-cdp-profile');
if (!fs.existsSync(PREVIEW)) fs.mkdirSync(PREVIEW, { recursive: true });

const pages = [
  { file: 'index.html', name: 'home', full: true },
  { file: 'zodiac.html', name: 'atlas', full: true },
  { file: 'animals/rat.html', name: 'animal-rat', full: true },
  { file: 'animals/dragon.html', name: 'animal-dragon', full: false },
  { file: 'origin.html', name: 'origin', full: false },
  { file: 'culture.html', name: 'culture', full: true },
  { file: 'quiz.html', name: 'quiz', full: false },
  { file: 'match.html', name: 'match', full: true },
  { file: 'journey.html', name: 'journey', full: false },
  { file: 'about.html', name: 'about', full: false }
];

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function waitForEndpoint() {
  for (let i = 0; i < 60; i++) {
    try {
      const res = await fetch('http://127.0.0.1:' + PORT + '/json/version');
      if (res.ok) return await res.json();
    } catch (err) { /* retry */ }
    await sleep(250);
  }
  throw new Error('Edge DevTools endpoint did not start');
}

function createClient(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    let id = 0;
    const pending = new Map();
    const listeners = new Map();
    ws.onopen = () => resolve({
      send(method, params) {
        return new Promise((res, rej) => {
          const msgId = ++id;
          pending.set(msgId, { res, rej });
          ws.send(JSON.stringify({ id: msgId, method, params: params || {} }));
        });
      },
      on(event, handler) {
        if (!listeners.has(event)) listeners.set(event, []);
        listeners.get(event).push(handler);
      },
      close() { try { ws.close(); } catch (err) { /* ignore */ } }
    });
    ws.onerror = (err) => reject(err);
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.id && pending.has(msg.id)) {
        const p = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) p.rej(new Error(msg.error.message));
        else p.res(msg.result);
      } else if (msg.method) {
        const handlers = listeners.get(msg.method) || [];
        for (const fn of handlers) fn(msg.params);
      }
    };
  });
}

async function main() {
  const child = spawn(EDGE, [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    '--remote-debugging-port=' + PORT,
    '--user-data-dir=' + PROFILE,
    'about:blank'
  ], { stdio: 'ignore', detached: false });

  const report = { generatedAt: new Date().toISOString(), pages: [], console: [] };
  try {
    await waitForEndpoint();
    const tabRes = await fetch('http://127.0.0.1:' + PORT + '/json/new?about:blank', { method: 'PUT' });
    const tab = await tabRes.json();
    const client = await createClient(tab.webSocketDebuggerUrl);

    await client.send('Page.enable');
    await client.send('Runtime.enable');
    await client.send('Log.enable');
    await client.send('Console.enable');

    let pageErrors = [];
    client.on('Runtime.exceptionThrown', (params) => {
      const detail = params.exceptionDetails || {};
      pageErrors.push((detail.text || 'Runtime exception') + ' ' + (detail.exception && detail.exception.description ? detail.exception.description : ''));
    });
    client.on('Log.entryAdded', (params) => {
      const entry = params.entry || {};
      if (entry.level === 'error') pageErrors.push('Log: ' + entry.text);
    });
    client.on('Console.messageAdded', (params) => {
      const msg = params.message || {};
      if (msg.level === 'error') pageErrors.push('Console: ' + msg.text);
    });

    for (const page of pages) {
      pageErrors = [];
      await client.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 1000, deviceScaleFactor: 1, mobile: false });
      await client.send('Page.navigate', { url: pathToFileURL(path.join(ROOT, page.file)).href });
      await sleep(1400);

      const metrics = await client.send('Page.getLayoutMetrics');
      const content = metrics.cssContentSize || metrics.contentSize;
      const pageHeight = Math.max(1000, Math.min(16000, Math.ceil(content.height)));
      const width = Math.min(1440, Math.ceil(content.width));

      /* 滚动触发 reveal，再回到顶部 */
      await client.send('Runtime.evaluate', {
        expression: `(async () => {
          const h = Math.max(document.body.scrollHeight, document.documentElement.scrollHeight);
          for (let y = 0; y < h; y += 650) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 55)); }
          window.scrollTo(0, 0);
          await new Promise(r => setTimeout(r, 650));
        })()`,
        awaitPromise: true
      });

      const topShot = await client.send('Page.captureScreenshot', {
        format: 'png',
        captureBeyondViewport: false,
        fromSurface: true
      });
      fs.writeFileSync(path.join(PREVIEW, page.name + '-desktop.png'), Buffer.from(topShot.data, 'base64'));

      let revealInfo = null;
      if (page.name === 'home') {
        await client.send('Runtime.evaluate', {
          expression: `(function(){ var el=document.getElementById('gates'); if(el){el.scrollIntoView();} return true; }())`
        });
        await sleep(2200);
        const gateShot = await client.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false, fromSurface: true });
        fs.writeFileSync(path.join(PREVIEW, 'home-gates-viewport.png'), Buffer.from(gateShot.data, 'base64'));
        const infoRes = await client.send('Runtime.evaluate', {
          expression: `JSON.stringify({ visible: document.querySelectorAll('[data-reveal].is-visible').length, total: document.querySelectorAll('[data-reveal]').length, scrollY: window.scrollY, gatesTop: document.getElementById('gates').getBoundingClientRect().top })`,
          returnByValue: true
        });
        revealInfo = infoRes.result.value;
        await client.send('Runtime.evaluate', { expression: 'window.scrollTo(0,0);' });
        await sleep(500);
      }

      if (page.full) {
        await client.send('Runtime.evaluate', {
          expression: `document.querySelectorAll('[data-reveal]').forEach(function(el){el.classList.add('is-visible');});`
        });
        await sleep(1300);
        const fullShot = await client.send('Page.captureScreenshot', {
          format: 'png',
          captureBeyondViewport: true,
          fromSurface: true,
          clip: { x: 0, y: 0, width: width, height: pageHeight, scale: 1 }
        });
        fs.writeFileSync(path.join(PREVIEW, page.name + '-full.png'), Buffer.from(fullShot.data, 'base64'));
      }

      report.pages.push({ name: page.name, file: page.file, width: width, height: pageHeight, errors: pageErrors.slice(), revealInfo: revealInfo });
      if (pageErrors.length) console.log('ERROR', page.name, pageErrors);
      else console.log('OK', page.name, width + 'x' + pageHeight);
    }

    /* 移动端抽样 */
    for (const item of [
      { file: 'index.html', name: 'home' },
      { file: 'animals/horse.html', name: 'animal-horse' },
      { file: 'culture.html', name: 'culture' }
    ]) {
      pageErrors = [];
      await client.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
      await client.send('Page.navigate', { url: pathToFileURL(path.join(ROOT, item.file)).href });
      await sleep(1600);
      const metrics = await client.send('Page.getLayoutMetrics');
      const content = metrics.cssContentSize || metrics.contentSize;
      const pageHeight = Math.max(844, Math.min(12000, Math.ceil(content.height)));
      await client.send('Runtime.evaluate', {
        expression: `(async () => { const h = Math.max(document.body.scrollHeight, document.documentElement.scrollHeight); for (let y = 0; y < h; y += 800) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 45)); } window.scrollTo(0, 0); document.querySelectorAll('[data-reveal]').forEach(function(el){el.classList.add('is-visible');}); await new Promise(r => setTimeout(r, 700)); })()`,
        awaitPromise: true
      });
      const mobileTop = await client.send('Page.captureScreenshot', {
        format: 'png', captureBeyondViewport: false, fromSurface: true
      });
      fs.writeFileSync(path.join(PREVIEW, item.name + '-mobile-top.png'), Buffer.from(mobileTop.data, 'base64'));
      const shot = await client.send('Page.captureScreenshot', {
        format: 'png',
        captureBeyondViewport: true,
        fromSurface: true,
        clip: { x: 0, y: 0, width: 390, height: pageHeight, scale: 1 }
      });
      fs.writeFileSync(path.join(PREVIEW, item.name + '-mobile.png'), Buffer.from(shot.data, 'base64'));
      report.pages.push({ name: item.name + '-mobile', file: item.file, width: 390, height: pageHeight, errors: pageErrors.slice() });
      console.log('OK', item.name + '-mobile', '390x' + pageHeight);
    }

    fs.writeFileSync(path.join(PREVIEW, 'browser-report.json'), JSON.stringify(report, null, 2));
    try { await client.send('Browser.close'); } catch (err) { /* Edge 可能已退出 */ }
    client.close();
  } catch (err) {
    console.error(err);
    process.exitCode = 1;
  } finally {
    try { await fetch('http://127.0.0.1:' + PORT + '/json/close/' + (await (await fetch('http://127.0.0.1:' + PORT + '/json/list')).json())[0].id); } catch (err) { /* ignore */ }
    try { child.kill(); } catch (err) { /* ignore */ }
  }
  console.log('screenshots written to preview/');
}

main();
