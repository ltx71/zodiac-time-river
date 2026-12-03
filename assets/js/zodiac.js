/* 生肖图谱：季节筛选与当前值肖标注 · 罗天祥 */
(function () {
  'use strict';
  var chips = document.querySelectorAll('.filter-chip');
  var cards = document.querySelectorAll('.atlas-card');
  var empty = document.getElementById('filterEmpty');
  var grid = document.getElementById('atlasGridInner');

  function applyFilter(filter) {
    var visible = 0;
    for (var i = 0; i < cards.length; i++) {
      var card = cards[i];
      var match = filter === 'all' || card.getAttribute('data-season') === filter;
      if (match) {
        card.className = card.className.replace(/\bis-hidden\b/g, '').replace(/\s{2,}/g, ' ');
        visible++;
      } else {
        if (card.className.indexOf('is-hidden') === -1) { card.className += ' is-hidden'; }
      }
    }
    if (empty) { empty.hidden = visible > 0; }
    if (grid) { grid.setAttribute('data-visible', String(visible)); }
  }

  for (var i = 0; i < chips.length; i++) {
    chips[i].addEventListener('click', function () {
      for (var j = 0; j < chips.length; j++) {
        chips[j].className = 'filter-chip';
        chips[j].setAttribute('aria-pressed', 'false');
      }
      this.className = 'filter-chip is-active';
      this.setAttribute('aria-pressed', 'true');
      applyFilter(this.getAttribute('data-filter'));
    });
  }

  /* 当前时辰对应的生肖由 app.js 写入；若脚本顺序变化，再做一次兜底 */
  if (window.ZODIAC_CURRENT) {
    for (var k = 0; k < cards.length; k++) {
      if (cards[k].getAttribute('data-id') === window.ZODIAC_CURRENT.id && cards[k].className.indexOf('is-now') === -1) {
        cards[k].className += ' is-now';
      }
    }
  }
}());
