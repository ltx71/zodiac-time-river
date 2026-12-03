/* 集印册：本地印章进度 + Canvas 生肖漫游证书 · 罗天祥 */
(function () {
  'use strict';
  var animals = window.ZODIAC_DATA || [];
  var store = window.ZODIAC_STORE;
  var stamps = document.querySelectorAll('.stamp-slot');
  var countNode = document.getElementById('journeyCount');
  var ring = document.getElementById('journeyRing');
  var ringLabel = document.getElementById('journeyRingLabel');
  var tip = document.getElementById('passportTip');
  var missingBox = document.getElementById('missingLinks');
  var ownerNode = document.getElementById('passportOwner');
  var noNode = document.getElementById('passportNo');
  var nameInput = document.getElementById('visitorName');
  var form = document.getElementById('certificateForm');
  var canvas = document.getElementById('certificateCanvas');
  var placeholder = document.getElementById('certificatePlaceholder');
  var preview = document.querySelector('.certificate-preview');
  var actions = document.getElementById('certificateActions');
  var download = document.getElementById('downloadCert');
  var reset = document.getElementById('journeyReset');

  if (!store) { return; }

  function loadName() {
    try { return window.localStorage.getItem('sxjy:visitorName') || ''; }
    catch (err) { return ''; }
  }

  function saveName(value) {
    try { window.localStorage.setItem('sxjy:visitorName', value); }
    catch (err) { /* 忽略本地存储限制 */ }
  }

  function passportNumber() {
    var key = 'sxjy:passportNo';
    var value = '';
    try { value = window.localStorage.getItem(key) || ''; }
    catch (err) { value = ''; }
    if (!value) {
      var d = new Date();
      var date = String(d.getFullYear()) + String(d.getMonth() + 1 < 10 ? '0' : '') + String(d.getMonth() + 1) + String(d.getDate() < 10 ? '0' : '') + String(d.getDate());
      value = 'SX-' + date + '-' + String(Math.floor(Math.random() * 9000 + 1000));
      try { window.localStorage.setItem(key, value); } catch (err) { /* ignore */ }
    }
    return value;
  }

  function labelFor(count) {
    if (count === 0) { return '尚未启程'; }
    if (count < 5) { return '初入星河'; }
    if (count < 9) { return '渐入佳境'; }
    if (count < 12) { return '只差几步'; }
    return '十二肖圆满';
  }

  function applyState() {
    var count = store.count();
    var collected = store.getCollected();
    countNode.textContent = String(count);
    ring.style.setProperty('--progress', String((count / 12) * 100));
    ringLabel.textContent = labelFor(count);
    if (missingBox) { missingBox.innerHTML = ''; }

    for (var i = 0; i < stamps.length; i++) {
      var id = stamps[i].getAttribute('data-stamp');
      var animal = null;
      for (var j = 0; j < animals.length; j++) { if (animals[j].id === id) { animal = animals[j]; } }
      var stateNode = stamps[i].querySelector('.stamp-state');
      if (collected.indexOf(id) !== -1) {
        if (stamps[i].className.indexOf('is-collected') === -1) { stamps[i].className += ' is-collected'; }
        if (stateNode) { stateNode.textContent = '已至'; }
        stamps[i].setAttribute('aria-label', (animal ? animal.name : '') + '印章，已点亮');
      } else {
        stamps[i].className = stamps[i].className.replace(/\s*is-collected\b/g, '');
        if (stateNode) { stateNode.textContent = '未至'; }
        stamps[i].setAttribute('aria-label', (animal ? animal.name : '') + '印章，尚未点亮');
        if (animal && missingBox) {
          var link = document.createElement('a');
          link.href = animal.url;
          link.textContent = '还差 ' + animal.name;
          missingBox.appendChild(link);
        }
      }
    }

    if (count === 12) {
      if (tip) { tip.textContent = '十二枚印章已集齐。你可以生成一张完整的“生肖漫游者”证书。'; }
    } else if (count === 0) {
      if (tip) { tip.textContent = '还差 12 枚印章。挑一扇门，开始你的生肖旅行。'; }
    } else {
      if (tip) { tip.textContent = '已点亮 ' + count + ' 枚，还差 ' + (12 - count) + ' 枚。不必赶路，印章会一直在这里。'; }
    }
    updateOwner();
  }

  function updateOwner() {
    var name = (nameInput && nameInput.value.trim()) || loadName() || '访客';
    if (ownerNode) { ownerNode.textContent = name; }
    if (noNode) { noNode.textContent = passportNumber(); }
  }

  function drawCertificate(name) {
    if (!canvas || !canvas.getContext) { return false; }
    var ctx = canvas.getContext('2d');
    var W = canvas.width;
    var H = canvas.height;
    var count = store.count();
    var collected = store.getCollected();
    var date = new Date();
    var dateText = date.getFullYear() + ' 年 ' + (date.getMonth() + 1) + ' 月 ' + date.getDate() + ' 日';

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, H);

    var bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#f6ebd7');
    bg.addColorStop(.55, '#efdfc3');
    bg.addColorStop(1, '#e7d2ae');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    /* 纸纹 */
    ctx.save();
    ctx.globalAlpha = .05;
    ctx.strokeStyle = '#6b4a2b';
    for (var i = 0; i < 70; i++) {
      ctx.beginPath();
      ctx.moveTo((i * 233) % W, 0);
      ctx.lineTo(((i * 233) % W) - 90, H);
      ctx.stroke();
    }
    ctx.restore();

    /* 星点 */
    for (var s = 0; s < 44; s++) {
      var sx = (s * 137 + 70) % W;
      var sy = (s * 83 + 50) % H;
      ctx.beginPath();
      ctx.arc(sx, sy, s % 5 === 0 ? 2 : 1, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(164, 118, 58, .32)';
      ctx.fill();
    }

    /* 边框 */
    ctx.strokeStyle = 'rgba(130, 89, 44, .55)';
    ctx.lineWidth = 2;
    ctx.strokeRect(44, 44, W - 88, H - 88);
    ctx.strokeStyle = 'rgba(164, 62, 45, .55)';
    ctx.lineWidth = 1;
    ctx.strokeRect(58, 58, W - 116, H - 116);
    ctx.strokeStyle = 'rgba(130, 89, 44, .25)';
    ctx.strokeRect(66, 66, W - 132, H - 132);

    /* 四角装饰 */
    function corner(x, y, dx, dy) {
      ctx.save();
      ctx.translate(x, y);
      ctx.strokeStyle = 'rgba(164, 62, 45, .45)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, 28 * dy);
      ctx.lineTo(0, 0);
      ctx.lineTo(28 * dx, 0);
      ctx.stroke();
      ctx.restore();
    }
    corner(82, 82, 1, 1);
    corner(W - 82, 82, -1, 1);
    corner(82, H - 82, 1, -1);
    corner(W - 82, H - 82, -1, -1);

    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#8b6a3d';
    ctx.font = '22px KaiTi, STKaiti, serif';
    ctx.fillText('十 二 生 肖 · 灵 兽 星 河', W / 2, 136);
    ctx.fillStyle = 'rgba(139, 106, 61, .45)';
    ctx.font = '12px Georgia, serif';
    ctx.fillText('T H E   T W E L V E   Z O D I A C', W / 2, 164);

    ctx.fillStyle = '#2b2118';
    ctx.font = '74px KaiTi, STKaiti, serif';
    ctx.fillText('生肖漫游者', W / 2, 286);
    ctx.fillStyle = '#8b6a3d';
    ctx.font = '18px Microsoft YaHei, sans-serif';
    ctx.fillText('CERTIFICATE  OF  ZODIAC  JOURNEY', W / 2, 322);

    ctx.fillStyle = '#806a50';
    ctx.font = '19px Microsoft YaHei, sans-serif';
    ctx.fillText('兹 证 明', W / 2, 382);

    var fontSize = name.length > 8 ? 48 : 62;
    ctx.fillStyle = '#a03226';
    ctx.font = fontSize + 'px KaiTi, STKaiti, serif';
    ctx.fillText(name, W / 2, 470);
    ctx.strokeStyle = 'rgba(160, 50, 38, .35)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(W / 2 - 160, 490);
    ctx.lineTo(W / 2 + 160, 490);
    ctx.stroke();

    ctx.fillStyle = '#5e5142';
    ctx.font = '20px Microsoft YaHei, sans-serif';
    ctx.fillText('已完成「十二生肖·灵兽星河」数字文化展的漫游，', W / 2, 550);
    ctx.fillText('集得生肖印章 ' + count + ' / 12 枚。', W / 2, 584);

    /* 十二枚印章字符 */
    var startX = 214;
    var gap = 104;
    for (var a = 0; a < animals.length; a++) {
      var x = startX + a * gap;
      var y = 700;
      var visited = collected.indexOf(animals[a].id) !== -1;
      ctx.beginPath();
      ctx.arc(x, y, 34, 0, Math.PI * 2);
      ctx.fillStyle = visited ? 'rgba(164, 62, 45, .10)' : 'rgba(110, 92, 70, .04)';
      ctx.fill();
      ctx.strokeStyle = visited ? 'rgba(164, 62, 45, .6)' : 'rgba(110, 92, 70, .18)';
      ctx.lineWidth = visited ? 1.8 : 1;
      ctx.stroke();
      ctx.fillStyle = visited ? '#a03226' : 'rgba(90, 74, 56, .28)';
      ctx.font = '30px KaiTi, STKaiti, serif';
      ctx.fillText(animals[a].name, x, y + 11);
      ctx.fillStyle = visited ? 'rgba(160, 50, 38, .65)' : 'rgba(90, 74, 56, .25)';
      ctx.font = '11px Microsoft YaHei, sans-serif';
      ctx.fillText(animals[a].branch, x, y + 58);
    }

    ctx.textAlign = 'left';
    ctx.fillStyle = '#806a50';
    ctx.font = '17px Microsoft YaHei, sans-serif';
    ctx.fillText('签发日期', 190, 846);
    ctx.fillStyle = '#3b3025';
    ctx.font = '22px KaiTi, STKaiti, serif';
    ctx.fillText(dateText, 190, 880);

    ctx.fillStyle = '#806a50';
    ctx.font = '17px Microsoft YaHei, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText('项目统筹 / 视觉 / 前端', 1270, 846);
    ctx.fillStyle = '#3b3025';
    ctx.font = '24px KaiTi, STKaiti, serif';
    ctx.fillText('罗天祥', 1270, 880);

    /* 红印 */
    ctx.save();
    ctx.translate(1355, 885);
    ctx.rotate(-5 * Math.PI / 180);
    ctx.strokeStyle = 'rgba(160, 50, 38, .78)';
    ctx.lineWidth = 2;
    ctx.strokeRect(-34, -34, 68, 68);
    ctx.fillStyle = 'rgba(160, 50, 38, .88)';
    ctx.font = '38px KaiTi, STKaiti, serif';
    ctx.textAlign = 'center';
    ctx.fillText('罗', 0, 14);
    ctx.restore();

    ctx.textAlign = 'center';
    ctx.fillStyle = 'rgba(94, 81, 66, .62)';
    ctx.font = '13px Microsoft YaHei, sans-serif';
    ctx.fillText('© 2026 罗天祥 · 保留所有权利 · 本证书仅记录本机浏览进度，不作等级、运势或命理判断', W / 2, 945);

    preview.className = 'certificate-preview has-cert';
    canvas.setAttribute('aria-label', name + '的生肖漫游证书，已集 ' + count + ' 枚印章');
    var dataUrl = canvas.toDataURL('image/png');
    download.href = dataUrl;
    download.setAttribute('download', '生肖漫游证书-' + name + '.png');
    actions.hidden = false;
    return true;
  }

  if (nameInput) {
    var saved = loadName();
    if (saved) { nameInput.value = saved; }
    nameInput.addEventListener('input', function () {
      saveName(nameInput.value.trim());
      updateOwner();
    });
  }

  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = nameInput ? nameInput.value.trim() : '';
      if (!name) {
        if (window.SXJY_TOAST) { window.SXJY_TOAST('请先写下证书上的名字。'); }
        if (nameInput) { nameInput.focus(); }
        return;
      }
      if (store.count() === 0) {
        if (window.SXJY_TOAST) { window.SXJY_TOAST('至少抵达一个生肖页面、点亮一枚印章后，才能生成证书。'); }
        return;
      }
      saveName(name);
      updateOwner();
      if (drawCertificate(name) && window.SXJY_TOAST) {
        window.SXJY_TOAST('证书已生成，可保存为 PNG。');
      }
    });
  }

  if (reset) {
    reset.addEventListener('click', function () {
      if (!window.confirm('确定清空本机的集印记录吗？此操作不会影响网页内容，清空后需要重新访问生肖页面集印。')) { return; }
      store.clear();
      if (preview) { preview.className = 'certificate-preview'; }
      if (actions) { actions.hidden = true; }
      if (placeholder) { placeholder.hidden = false; }
      applyState();
      if (window.SXJY_TOAST) { window.SXJY_TOAST('集印册已清空，旅行可以重新开始。'); }
    });
  }

  applyState();
}());
