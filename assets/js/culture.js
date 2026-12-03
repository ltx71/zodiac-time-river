/* 文化生活页：主题选项卡 + 翻牌识成语 · 罗天祥 */
(function () {
  'use strict';

  /* ---------- 选项卡 ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.culture-tab'));
  var panels = Array.prototype.slice.call(document.querySelectorAll('.culture-panel'));

  function activateTab(tab) {
    if (!tab) { return; }
    for (var i = 0; i < tabs.length; i++) {
      var selected = tabs[i] === tab;
      tabs[i].className = 'culture-tab' + (selected ? ' is-active' : '');
      tabs[i].setAttribute('aria-selected', selected ? 'true' : 'false');
      tabs[i].setAttribute('tabindex', selected ? '0' : '-1');
    }
    var key = tab.getAttribute('data-tab');
    for (var j = 0; j < panels.length; j++) {
      if (panels[j].getAttribute('data-panel') === key) { panels[j].hidden = false; }
      else { panels[j].hidden = true; }
    }
  }

  for (var i = 0; i < tabs.length; i++) {
    tabs[i].addEventListener('click', function () { activateTab(this); });
    tabs[i].addEventListener('keydown', function (e) {
      var index = tabs.indexOf(this);
      var next = null;
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { next = tabs[(index + 1) % tabs.length]; }
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { next = tabs[(index - 1 + tabs.length) % tabs.length]; }
      else if (e.key === 'Home') { next = tabs[0]; }
      else if (e.key === 'End') { next = tabs[tabs.length - 1]; }
      if (next) { e.preventDefault(); activateTab(next); next.focus(); }
    });
  }

  /* ---------- 翻牌识成语 ---------- */
  var grid = document.getElementById('memoryGrid');
  var pairCount = document.getElementById('memoryPairs');
  var moveCount = document.getElementById('memoryMoves');
  var status = document.getElementById('memoryStatus');
  var reset = document.getElementById('memoryReset');
  var first = null;
  var second = null;
  var locked = false;
  var pairs = 0;
  var moves = 0;
  var cards = grid ? Array.prototype.slice.call(grid.querySelectorAll('.memory-card')) : [];

  function setStatus(message) {
    if (status) { status.textContent = message; }
  }

  function updateHud() {
    if (pairCount) { pairCount.textContent = String(pairs); }
    if (moveCount) { moveCount.textContent = String(moves); }
  }

  function clearSelection() {
    if (first) { first.className = first.className.replace(/\s*is-flipped\b/g, ''); }
    if (second) { second.className = second.className.replace(/\s*is-flipped\b/g, ''); }
    first = null;
    second = null;
    locked = false;
  }

  function onCardClick(e) {
    var card = e.currentTarget;
    if (locked || card.disabled || card.className.indexOf('is-flipped') !== -1 || card.className.indexOf('is-matched') !== -1) { return; }
    card.className += ' is-flipped';
    if (!first) {
      first = card;
      setStatus('已翻开第一张，再找一张与它相配的牌。');
      return;
    }
    second = card;
    moves++;
    updateHud();
    var isMatch = first.getAttribute('data-pair') === second.getAttribute('data-pair')
      && first.getAttribute('data-kind') !== second.getAttribute('data-kind');
    if (isMatch) {
      first.className += ' is-matched';
      second.className += ' is-matched';
      first.disabled = true;
      second.disabled = true;
      pairs++;
      updateHud();
      setStatus('配对成功：' + (second.getAttribute('data-meaning') || '') + '（已配对 ' + pairs + ' / 6）');
      first = null;
      second = null;
      if (pairs === 6) {
        setStatus('六对成语全部找到！你已经把六只动物请回了语言里。');
        if (grid) { grid.className += ' is-complete'; }
      }
    } else {
      locked = true;
      first.className += ' is-wrong';
      second.className += ' is-wrong';
      setStatus('这一次没有配对，再看一眼，它们会翻回去。');
      window.setTimeout(function () {
        if (first) { first.className = first.className.replace(/\s*is-(flipped|wrong)\b/g, ''); }
        if (second) { second.className = second.className.replace(/\s*is-(flipped|wrong)\b/g, ''); }
        first = null;
        second = null;
        locked = false;
      }, 840);
    }
  }

  for (var c = 0; c < cards.length; c++) {
    cards[c].addEventListener('click', onCardClick);
  }

  function shuffleCards() {
    if (!grid) { return; }
    var list = Array.prototype.slice.call(grid.querySelectorAll('.memory-card'));
    for (var i = list.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var temp = list[i];
      list[i] = list[j];
      list[j] = temp;
    }
    for (var k = 0; k < list.length; k++) { grid.appendChild(list[k]); }
  }

  function resetGame() {
    first = null;
    second = null;
    locked = false;
    pairs = 0;
    moves = 0;
    clearSelection();
    var list = grid ? grid.querySelectorAll('.memory-card') : [];
    for (var i = 0; i < list.length; i++) {
      list[i].className = 'memory-card';
      list[i].disabled = false;
      list[i].className = list[i].className.replace(/\s*is-complete\b/g, '');
    }
    if (grid) { grid.className = 'memory-grid'; }
    updateHud();
    setStatus('牌已重新洗好。点击任意一张，开始配对。');
    shuffleCards();
  }

  if (reset) { reset.addEventListener('click', resetGame); }
  updateHud();
}());
