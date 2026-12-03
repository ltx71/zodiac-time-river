/* ==========================================================================
   《十二生肖·灵兽星河》全站基础脚本
   作者：罗天祥 | 版权：© 2026 罗天祥，保留所有权利
   原生 JavaScript，无依赖；对不支持 IntersectionObserver 的浏览器降级处理。
   ========================================================================== */
(function () {
  'use strict';

  var doc = document;
  var root = doc.documentElement;
  var body = doc.body;
  var reduceMotionQuery = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var hasStorage = (function () {
    try {
      var k = '__sxjy_test__';
      window.localStorage.setItem(k, '1');
      window.localStorage.removeItem(k);
      return true;
    } catch (err) { return false; }
  })();
  var memoryStore = {};

  function storageGet(key, fallback) {
    try {
      if (!hasStorage) { return memoryStore.hasOwnProperty(key) ? memoryStore[key] : fallback; }
      var value = window.localStorage.getItem(key);
      return value === null ? fallback : value;
    } catch (err) { return fallback; }
  }

  function storageSet(key, value) {
    try {
      if (hasStorage) { window.localStorage.setItem(key, value); }
      else { memoryStore[key] = value; }
    } catch (err) { memoryStore[key] = value; }
  }

  function storageRemove(key) {
    try {
      if (hasStorage) { window.localStorage.removeItem(key); }
      delete memoryStore[key];
    } catch (err) { delete memoryStore[key]; }
  }

  function getMotionOff() {
    return storageGet('sxjy:motion', 'on') === 'off';
  }

  function applyMotion(off) {
    if (off) { root.className += ' reduce-motion'; }
    else { root.className = root.className.replace(/\breduce-motion\b/g, '').replace(/\s{2,}/g, ' '); }
    var toggle = doc.getElementById('motionToggle');
    if (toggle) {
      toggle.setAttribute('aria-pressed', off ? 'true' : 'false');
      toggle.setAttribute('title', off ? '开启动态效果' : '关闭动态效果');
      toggle.setAttribute('aria-label', off ? '开启动态效果' : '关闭动态效果');
    }
    if (window.SXJY_STARS) { window.SXJY_STARS.setPaused(off || (reduceMotionQuery && reduceMotionQuery.matches)); }
  }

  /* ---------- 本机集印数据 ---------- */
  var STORE_KEY = 'sxjy:collected';
  var ZODIAC_STORE = {
    getCollected: function () {
      var raw = storageGet(STORE_KEY, '[]');
      try {
        var list = JSON.parse(raw);
        return Object.prototype.toString.call(list) === '[object Array]' ? list : [];
      } catch (err) { return []; }
    },
    has: function (id) { return this.getCollected().indexOf(id) !== -1; },
    add: function (id) {
      var list = this.getCollected();
      if (list.indexOf(id) === -1) {
        list.push(id);
        storageSet(STORE_KEY, JSON.stringify(list));
        updateProgress();
        return true;
      }
      return false;
    },
    clear: function () { storageRemove(STORE_KEY); updateProgress(); },
    count: function () { return this.getCollected().length; }
  };
  window.ZODIAC_STORE = ZODIAC_STORE;

  function updateProgress() {
    var count = ZODIAC_STORE.count();
    var text = doc.getElementById('sealProgressText');
    if (text) { text.textContent = count + ' / 12'; }
    var progressLink = doc.querySelector('.seal-progress');
    if (progressLink) { progressLink.setAttribute('aria-label', '查看集印进度，已收集 ' + count + ' 枚，共 12 枚'); }
  }

  function showToast(message) {
    var toast = doc.getElementById('toast');
    if (!toast) {
      toast = doc.createElement('div');
      toast.id = 'toast';
      toast.className = 'toast';
      toast.setAttribute('role', 'status');
      toast.setAttribute('aria-live', 'polite');
      body.appendChild(toast);
    }
    toast.textContent = message;
    toast.className = 'toast is-visible';
    window.clearTimeout(showToast.timer);
    showToast.timer = window.setTimeout(function () { toast.className = 'toast'; }, 3200);
  }
  window.SXJY_TOAST = showToast;

  /* ---------- 当前时辰 ---------- */
  var HOURS = [
    { id: 'rat', name: '鼠', branch: '子', label: '子时', time: '23:00—00:59', start: 23, end: 1 },
    { id: 'ox', name: '牛', branch: '丑', label: '丑时', time: '01:00—02:59', start: 1, end: 3 },
    { id: 'tiger', name: '虎', branch: '寅', label: '寅时', time: '03:00—04:59', start: 3, end: 5 },
    { id: 'rabbit', name: '兔', branch: '卯', label: '卯时', time: '05:00—06:59', start: 5, end: 7 },
    { id: 'dragon', name: '龙', branch: '辰', label: '辰时', time: '07:00—08:59', start: 7, end: 9 },
    { id: 'snake', name: '蛇', branch: '巳', label: '巳时', time: '09:00—10:59', start: 9, end: 11 },
    { id: 'horse', name: '马', branch: '午', label: '午时', time: '11:00—12:59', start: 11, end: 13 },
    { id: 'goat', name: '羊', branch: '未', label: '未时', time: '13:00—14:59', start: 13, end: 15 },
    { id: 'monkey', name: '猴', branch: '申', label: '申时', time: '15:00—16:59', start: 15, end: 17 },
    { id: 'rooster', name: '鸡', branch: '酉', label: '酉时', time: '17:00—18:59', start: 17, end: 19 },
    { id: 'dog', name: '狗', branch: '戌', label: '戌时', time: '19:00—20:59', start: 19, end: 21 },
    { id: 'pig', name: '猪', branch: '亥', label: '亥时', time: '21:00—22:59', start: 21, end: 23 }
  ];

  function getCurrentHour() {
    var h = new Date().getHours();
    if (h >= 23 || h < 1) { return HOURS[0]; }
    for (var i = 1; i < HOURS.length; i++) {
      if (h >= HOURS[i].start && h < HOURS[i].end) { return HOURS[i]; }
    }
    return HOURS[0];
  }

  function paintCurrentHour() {
    var current = getCurrentHour();
    window.ZODIAC_CURRENT = current;
    var liveHour = doc.getElementById('liveHour');
    var liveRange = doc.getElementById('liveRange');
    if (liveHour) { liveHour.textContent = current.name; }
    if (liveRange) { liveRange.textContent = current.label + ' · ' + current.time; }
    var atlasChar = doc.getElementById('atlasNowChar');
    var atlasName = doc.getElementById('atlasNowName');
    var atlasTime = doc.getElementById('atlasNowTime');
    if (atlasChar) { atlasChar.textContent = current.name; }
    if (atlasName) { atlasName.textContent = current.branch + '时 · 属肖' + current.name; }
    if (atlasTime) { atlasTime.textContent = current.time + ' · 此刻自动标注'; }
    var cards = doc.querySelectorAll('.atlas-card');
    for (var i = 0; i < cards.length; i++) {
      if (cards[i].getAttribute('data-id') === current.id) { cards[i].className += ' is-now'; }
    }
  }

  /* ---------- 星场 ---------- */
  function initStars() {
    var canvas = doc.getElementById('starfield');
    if (!canvas || !canvas.getContext) { return; }
    var ctx = canvas.getContext('2d');
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var stars = [];
    var meteors = [];
    var width = 0;
    var height = 0;
    var raf = null;
    var paused = getMotionOff() || !!(reduceMotionQuery && reduceMotionQuery.matches);
    var lastTime = 0;

    function resize() {
      width = window.innerWidth;
      height = window.innerHeight;
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      canvas.style.width = width + 'px';
      canvas.style.height = height + 'px';
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var count = Math.max(38, Math.min(110, Math.floor(width * height / 17000)));
      stars = [];
      for (var i = 0; i < count; i++) {
        stars.push({
          x: Math.random() * width,
          y: Math.random() * height,
          r: Math.random() * 1.25 + .25,
          a: Math.random() * .55 + .16,
          speed: Math.random() * .02 + .006,
          phase: Math.random() * Math.PI * 2
        });
      }
    }

    function draw(time) {
      if (!lastTime) { lastTime = time; }
      var delta = Math.min(50, time - lastTime);
      lastTime = time;
      ctx.clearRect(0, 0, width, height);
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i];
        s.phase += s.speed * (delta / 16);
        var alpha = s.a + Math.sin(s.phase) * .16;
        if (alpha < .04) { alpha = .04; }
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(236, 222, 197,' + alpha.toFixed(3) + ')';
        ctx.fill();
      }
      if (Math.random() < .0045 && meteors.length < 2) {
        meteors.push({ x: Math.random() * width * .8 + width * .1, y: Math.random() * height * .3, life: 1, len: 40 + Math.random() * 70 });
      }
      for (var m = meteors.length - 1; m >= 0; m--) {
        var meteor = meteors[m];
        meteor.x += 4.8;
        meteor.y += 2.1;
        meteor.life -= .012;
        if (meteor.life <= 0) { meteors.splice(m, 1); continue; }
        var grad = ctx.createLinearGradient(meteor.x, meteor.y, meteor.x - meteor.len, meteor.y - meteor.len * .44);
        grad.addColorStop(0, 'rgba(240, 220, 168,' + meteor.life.toFixed(2) + ')');
        grad.addColorStop(1, 'rgba(240, 220, 168,0)');
        ctx.strokeStyle = grad;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(meteor.x, meteor.y);
        ctx.lineTo(meteor.x - meteor.len, meteor.y - meteor.len * .44);
        ctx.stroke();
      }
      if (!paused) { raf = window.requestAnimationFrame(draw); }
      else { raf = null; }
    }

    function start() {
      if (raf === null && !paused) { lastTime = 0; raf = window.requestAnimationFrame(draw); }
    }

    function setPaused(value) {
      paused = value;
      if (paused && raf !== null) { window.cancelAnimationFrame(raf); raf = null; ctx.clearRect(0, 0, width, height); }
      else if (!paused) { start(); }
    }

    resize();
    draw(0);
    window.addEventListener('resize', function () {
      resize();
      if (paused) { ctx.clearRect(0, 0, width, height); }
    });
    doc.addEventListener('visibilitychange', function () {
      if (doc.hidden) { if (raf !== null) { window.cancelAnimationFrame(raf); raf = null; } }
      else { start(); }
    });
    if (reduceMotionQuery && reduceMotionQuery.addEventListener) {
      reduceMotionQuery.addEventListener('change', function (e) { setPaused(e.matches || getMotionOff()); });
    }
    window.SXJY_STARS = { setPaused: setPaused };
  }

  /* ---------- 入场揭示 ---------- */
  function initReveal() {
    var items = doc.querySelectorAll('[data-reveal]');
    if (!items.length) { return; }
    if (!('IntersectionObserver' in window)) {
      for (var i = 0; i < items.length; i++) { items[i].className += ' is-visible'; }
      return;
    }
    var observer = new IntersectionObserver(function (entries) {
      for (var j = 0; j < entries.length; j++) {
        if (entries[j].isIntersecting) {
          var el = entries[j].target;
          var delay = parseInt(el.getAttribute('data-delay') || '0', 10);
          el.style.transitionDelay = delay + 'ms';
          el.className += ' is-visible';
          observer.unobserve(el);
        }
      }
    }, { threshold: .08, rootMargin: '0px 0px -30px 0px' });
    for (var k = 0; k < items.length; k++) { observer.observe(items[k]); }
  }

  /* ---------- 顶部导航、滚动进度、回到顶部 ---------- */
  function initChrome() {
    var header = doc.getElementById('siteHeader');
    var scrollBar = doc.getElementById('scrollBar');
    var backTop = doc.getElementById('backTop');
    var navToggle = doc.getElementById('navToggle');
    var nav = doc.getElementById('siteNav');
    var lastY = 0;

    function onScroll() {
      var y = window.pageYOffset || doc.documentElement.scrollTop;
      if (header) {
        if (y > 30) { header.className += ' is-scrolled'; }
        else { header.className = header.className.replace(/\bis-scrolled\b/g, '').replace(/\s{2,}/g, ' '); }
      }
      if (scrollBar) {
        var max = doc.documentElement.scrollHeight - window.innerHeight;
        scrollBar.style.width = (max > 0 ? (y / max) * 100 : 0) + '%';
      }
      if (backTop) {
        if (y > 700) { backTop.className += ' is-visible'; }
        else { backTop.className = backTop.className.replace(/\bis-visible\b/g, '').replace(/\s{2,}/g, ' '); }
      }
      lastY = y;
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    if (backTop) {
      backTop.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: getMotionOff() || (reduceMotionQuery && reduceMotionQuery.matches) ? 'auto' : 'smooth' });
      });
    }

    function closeNav() {
      if (!nav || !navToggle) { return; }
      nav.className = 'site-nav';
      navToggle.setAttribute('aria-expanded', 'false');
      navToggle.setAttribute('aria-label', '打开导航菜单');
    }

    if (navToggle && nav) {
      navToggle.addEventListener('click', function () {
        var open = navToggle.getAttribute('aria-expanded') === 'true';
        if (open) { closeNav(); }
        else {
          nav.className = 'site-nav is-open';
          navToggle.setAttribute('aria-expanded', 'true');
          navToggle.setAttribute('aria-label', '关闭导航菜单');
        }
      });
      doc.addEventListener('click', function (e) {
        if (!nav || nav.className.indexOf('is-open') === -1) { return; }
        if (!nav.contains(e.target) && !navToggle.contains(e.target)) { closeNav(); }
      });
      doc.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') { closeNav(); }
      });
      window.addEventListener('resize', function () {
        if (window.innerWidth > 1120) { closeNav(); }
      });
    }

    /* 同页锚点滚动，避开 fixed header */
    doc.addEventListener('click', function (e) {
      var target = e.target;
      while (target && target !== doc) {
        if (target.tagName === 'A') { break; }
        target = target.parentNode;
      }
      if (!target || target.tagName !== 'A') { return; }
      var href = target.getAttribute('href') || '';
      if (href.charAt(0) !== '#' || href.length < 2) { return; }
      var node = doc.getElementById(href.slice(1));
      if (!node) { return; }
      e.preventDefault();
      var top = node.getBoundingClientRect().top + (window.pageYOffset || doc.documentElement.scrollTop) - 84;
      window.scrollTo({ top: top, behavior: getMotionOff() || (reduceMotionQuery && reduceMotionQuery.matches) ? 'auto' : 'smooth' });
      try {
        if (history.replaceState) { history.replaceState(null, '', href); }
      } catch (err) { /* file:// 或旧浏览器可能限制地址栏写入 */ }
    });
  }

  /* ---------- 页面转场 ---------- */
  function initTransitions() {
    if (getMotionOff() || (reduceMotionQuery && reduceMotionQuery.matches)) { return; }
    var veil = doc.getElementById('pageVeil');
    if (!veil) { return; }
    doc.addEventListener('click', function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) { return; }
      var target = e.target;
      while (target && target !== doc) {
        if (target.tagName === 'A') { break; }
        target = target.parentNode;
      }
      if (!target || target.tagName !== 'A') { return; }
      if (target.target === '_blank' || target.hasAttribute('download')) { return; }
      var href = target.getAttribute('href');
      if (!href || href.charAt(0) === '#' || href.indexOf('http') === 0 || href.indexOf('mailto:') === 0 || href.indexOf('javascript:') === 0) { return; }
      if (href.indexOf('.html') === -1) { return; }
      e.preventDefault();
      veil.className = 'page-veil is-leaving';
      window.setTimeout(function () { window.location.href = target.href; }, 280);
    });
  }

  /* ---------- 动效开关 ---------- */
  function initMotionToggle() {
    var toggle = doc.getElementById('motionToggle');
    applyMotion(getMotionOff());
    if (!toggle) { return; }
    toggle.addEventListener('click', function () {
      var off = !getMotionOff();
      storageSet('sxjy:motion', off ? 'off' : 'on');
      applyMotion(off);
      showToast(off ? '已关闭动态效果，阅读更安静。' : '已开启动态效果，星图重新流动。');
    });
  }

  /* ---------- 指针光晕与倾斜 ---------- */
  function initPointer() {
    var fine = window.matchMedia ? window.matchMedia('(hover: hover) and (pointer: fine)') : null;
    var glow = doc.getElementById('cursorGlow');
    if (!glow || !fine || !fine.matches) { return; }
    var x = 0, y = 0, tx = 0, ty = 0, started = false;
    doc.addEventListener('mousemove', function (e) {
      tx = e.clientX; ty = e.clientY;
      if (!started) { body.className += ' has-pointer'; started = true; }
    });
    function loop() {
      x += (tx - x) * .12;
      y += (ty - y) * .12;
      glow.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)';
      window.requestAnimationFrame(loop);
    }
    loop();
  }

  /* ---------- 当前页自动集印 ---------- */
  function initCollection() {
    updateProgress();
    var animalId = body.getAttribute('data-animal');
    if (animalId) {
      var isNew = ZODIAC_STORE.add(animalId);
      var name = body.getAttribute('data-animal-name') || '';
      if (isNew) {
        window.setTimeout(function () { showToast('“' + name + '”已收入集印册 · 第 ' + ZODIAC_STORE.count() + ' 枚'); }, 760);
      } else {
        window.setTimeout(function () { showToast('“' + name + '”的印章已在本机集印册中。'); }, 760);
      }
    }
  }

  /* ---------- 启动 ---------- */
  function boot() {
    initStars();
    initChrome();
    initReveal();
    initTransitions();
    initMotionToggle();
    initPointer();
    paintCurrentHour();
    initCollection();
    if (reduceMotionQuery && reduceMotionQuery.addEventListener) {
      reduceMotionQuery.addEventListener('change', function (e) { applyMotion(e.matches || getMotionOff()); });
    }
  }

  if (doc.readyState === 'loading') { doc.addEventListener('DOMContentLoaded', boot); }
  else { boot(); }
}());
