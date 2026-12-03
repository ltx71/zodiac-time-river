/* 关键交互自动验收 + PPT 交互截图 · 罗天祥 */
'use strict';

const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

const ROOT = path.resolve(__dirname, '..');
const PREVIEW = path.join(ROOT, 'preview');
const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const PORT = 9444;
const PROFILE = path.join(PREVIEW, 'edge-interaction-profile');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForEndpoint() {
  for (let i = 0; i < 60; i++) {
    try {
      const res = await fetch('http://127.0.0.1:' + PORT + '/json/version');
      if (res.ok) return await res.json();
    } catch (err) { /* retry */ }
    await sleep(250);
  }
  throw new Error('DevTools endpoint failed');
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
      on(event, fn) {
        if (!listeners.has(event)) listeners.set(event, []);
        listeners.get(event).push(fn);
      },
      close() { try { ws.close(); } catch (err) { /* ignore */ } }
    });
    ws.onerror = reject;
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.id && pending.has(msg.id)) {
        const p = pending.get(msg.id); pending.delete(msg.id);
        if (msg.error) p.rej(new Error(msg.error.message)); else p.res(msg.result);
      } else if (msg.method) {
        for (const fn of listeners.get(msg.method) || []) fn(msg.params);
      }
    };
  });
}

async function main() {
  const child = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--remote-debugging-port=' + PORT, '--user-data-dir=' + PROFILE, 'about:blank'
  ], { stdio: 'ignore' });
  const report = { results: [], errors: [] };
  try {
    await waitForEndpoint();
    const tab = await (await fetch('http://127.0.0.1:' + PORT + '/json/new?about:blank', { method: 'PUT' })).json();
    const client = await createClient(tab.webSocketDebuggerUrl);
    await client.send('Page.enable');
    await client.send('Runtime.enable');
    await client.send('Log.enable');
    let pageErrors = [];
    client.on('Runtime.exceptionThrown', (p) => {
      const d = p.exceptionDetails || {};
      pageErrors.push((d.text || '') + ' ' + (d.exception && d.exception.description ? d.exception.description : ''));
    });
    client.on('Log.entryAdded', (p) => {
      if (p.entry && p.entry.level === 'error') pageErrors.push('Log: ' + p.entry.text);
    });
    await client.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 1000, deviceScaleFactor: 1, mobile: false });

    const evalJs = async (expression, awaitPromise) => {
      const res = await client.send('Runtime.evaluate', { expression, awaitPromise: !!awaitPromise, returnByValue: true, userGesture: true });
      if (res.exceptionDetails) throw new Error(res.exceptionDetails.text + ' ' + (res.exceptionDetails.exception ? res.exceptionDetails.exception.description : ''));
      return res.result ? res.result.value : undefined;
    };
    const go = async (file, delay) => {
      pageErrors = [];
      await client.send('Page.navigate', { url: pathToFileURL(path.join(ROOT, file)).href });
      await sleep(delay || 1200);
    };
    const shot = async (name) => {
      const s = await client.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false, fromSurface: true });
      fs.writeFileSync(path.join(PREVIEW, name), Buffer.from(s.data, 'base64'));
    };
    const scrollTo = async (selector) => {
      await evalJs(`(function(){var el=document.querySelector(${JSON.stringify(selector)}); if(el){el.scrollIntoView({block:'center'});} return true;}())`);
      await sleep(650);
    };
    const record = (name, pass, detail) => {
      report.results.push({ name, pass, detail, errors: pageErrors.slice() });
      console.log((pass ? 'PASS ' : 'FAIL ') + name + ' — ' + detail);
      if (pageErrors.length) report.errors.push({ name, errors: pageErrors.slice() });
    };

    /* 1. 寻肖 */
    await go('index.html');
    await evalJs(`(function(){var i=document.getElementById('birthYear'); i.value='2006'; var f=document.getElementById('yearForm'); if(f.dispatchEvent){f.dispatchEvent(new Event('submit',{cancelable:true,bubbles:true}));} else {f.onsubmit();} return true;}())`);
    await sleep(500);
    const yearText = await evalJs(`document.getElementById('yearResult').textContent`);
    record('寻肖 2006 → 狗', yearText.indexOf('狗') !== -1 && yearText.indexOf('地支戌') !== -1, yearText.slice(0, 80));

    /* 2. 文化选项卡 */
    await go('culture.html');
    await evalJs(`document.querySelector('[data-tab="stamp"]').click()`);
    await sleep(250);
    const tabState = await evalJs(`JSON.stringify({selected:document.querySelector('[data-tab="stamp"]').getAttribute('aria-selected'), visible:!document.getElementById('panel-stamp').hidden, hidden:document.getElementById('panel-time').hidden})`);
    record('文化选项卡切换', tabState.indexOf('"selected":"true"') !== -1 && tabState.indexOf('"visible":true') !== -1, tabState);

    /* 3. 翻牌全配对 */
    await evalJs(`(async function(){var cards=[].slice.call(document.querySelectorAll('.memory-card')); var pairs={}; cards.forEach(function(c){var p=c.getAttribute('data-pair'); if(!pairs[p])pairs[p]={}; pairs[p][c.getAttribute('data-kind')]=c;}); for(var p in pairs){ pairs[p].animal.click(); await new Promise(function(r){setTimeout(r,60);}); pairs[p].idiom.click(); await new Promise(function(r){setTimeout(r,120);}); } return true; }())`, true);
    await sleep(800);
    const memState = await evalJs(`JSON.stringify({pairs:document.getElementById('memoryPairs').textContent, matched:document.querySelectorAll('.memory-card.is-matched').length, status:document.getElementById('memoryStatus').textContent})`);
    record('翻牌识成语全部配对', memState.indexOf('"pairs":"6"') !== -1 && memState.indexOf('"matched":12') !== -1, memState);
    await scrollTo('#memoryGrid');
    await shot('interaction-memory.png');

    /* 4. 合肖盘 */
    await go('match.html');
    await evalJs(`(function(){var a=document.getElementById('signA'); var b=document.getElementById('signB'); a.value='dragon'; b.value='rooster'; a.dispatchEvent(new Event('change',{bubbles:true})); b.dispatchEvent(new Event('change',{bubbles:true})); return true;}())`);
    await sleep(400);
    const sixhe = await evalJs(`document.getElementById('matchResultTitle').textContent + '|' + document.getElementById('matchResultText').textContent`);
    record('合肖盘 龙 + 鸡 → 六合', sixhe.indexOf('六合') === 0, sixhe.slice(0, 80));
    await evalJs(`(function(){var a=document.getElementById('signA'); var b=document.getElementById('signB'); a.value='rat'; b.value='horse'; a.dispatchEvent(new Event('change',{bubbles:true})); b.dispatchEvent(new Event('change',{bubbles:true})); return true;}())`);
    await sleep(400);
    const chong = await evalJs(`document.getElementById('matchResultTitle').textContent`);
    record('合肖盘 鼠 + 马 → 相冲', chong === '相冲', chong);
    await scrollTo('.match-app');
    await shot('interaction-match.png');

    /* 5. 十题测验全对 */
    await go('quiz.html');
    await evalJs(`document.getElementById('quizStartBtn').click()`);
    await sleep(400);
    for (let i = 0; i < 10; i++) {
      const answer = await evalJs(`window.ZODIAC_QUIZ[${i}].answer`);
      await evalJs(`(function(){var el=document.querySelector('.quiz-option[data-index="${answer}"]'); el.click(); return true;}())`);
      await sleep(180);
      await evalJs(`document.getElementById('quizNext').click()`);
      await sleep(240);
    }
    await sleep(500);
    const quizState = await evalJs(`JSON.stringify({score:document.getElementById('resultScore').textContent, right:document.getElementById('resultRight').textContent, title:document.getElementById('resultTitle').textContent, visible:!document.getElementById('quizResult').hidden})`);
    record('生肖试炼十题全对', quizState.indexOf('"score":"10"') !== -1 && quizState.indexOf('"right":"10"') !== -1, quizState);
    await scrollTo('.quiz-shell');
    await shot('interaction-quiz.png');

    /* 6. 集印册 + Canvas 证书 */
    await go('journey.html');
    await evalJs(`(function(){localStorage.setItem('sxjy:collected', JSON.stringify(['rat','ox','tiger','rabbit','dragon','snake','horse','goat','monkey','rooster','dog','pig'])); return true;}())`);
    await client.send('Page.reload');
    await sleep(1300);
    const count = await evalJs(`document.getElementById('journeyCount').textContent`);
    const stampCount = await evalJs(`document.querySelectorAll('.stamp-slot.is-collected').length`);
    record('集印册读取十二枚印章', count === '12' && stampCount === 12, 'count=' + count + ', stamps=' + stampCount);
    await evalJs(`(function(){var n=document.getElementById('visitorName'); n.value='罗天祥'; n.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('certificateForm').dispatchEvent(new Event('submit',{cancelable:true,bubbles:true})); return true;}())`);
    await sleep(900);
    const cert = await evalJs(`JSON.stringify({actions:!document.getElementById('certificateActions').hidden, data:document.getElementById('downloadCert').href.slice(0,22), label:document.getElementById('certificateCanvas').getAttribute('aria-label')})`);
    record('Canvas 证书生成', cert.indexOf('"actions":true') !== -1 && cert.indexOf('data:image/png') !== -1, cert.slice(0, 90));
    await scrollTo('#certificate');
    await shot('interaction-journey.png');

    /* 7. 动效开关 */
    await go('index.html');
    await evalJs(`document.getElementById('motionToggle').click()`);
    await sleep(250);
    const motionOff = await evalJs(`document.documentElement.className.indexOf('reduce-motion') !== -1`);
    await evalJs(`document.getElementById('motionToggle').click()`);
    await sleep(250);
    const motionOn = await evalJs(`document.documentElement.className.indexOf('reduce-motion') === -1`);
    record('动效开关可逆', motionOff && motionOn, 'off=' + motionOff + ', on=' + motionOn);

    await client.send('Browser.close');
    client.close();
  } catch (err) {
    console.error(err);
    report.error = String(err && err.stack || err);
    process.exitCode = 1;
  } finally {
    try { child.kill(); } catch (err) { /* ignore */ }
  }
  fs.writeFileSync(path.join(PREVIEW, 'interaction-report.json'), JSON.stringify(report, null, 2));
  const failed = report.results.filter((r) => !r.pass);
  console.log('\n' + (failed.length ? 'FAILED ' + failed.length : 'ALL INTERACTION TESTS PASSED'));
  if (failed.length) process.exitCode = 1;
}

main();
