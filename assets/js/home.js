/* 首页：出生年份寻肖 + 星盘轻微视差 · 罗天祥 */
(function () {
  'use strict';
  var form = document.getElementById('yearForm');
  var input = document.getElementById('birthYear');
  var result = document.getElementById('yearResult');
  var animals = window.ZODIAC_DATA || [];

  function findSign(year) {
    var index = ((year - 4) % 12 + 12) % 12;
    return animals[index];
  }

  function showResult(html, isError) {
    if (!result) { return; }
    result.innerHTML = html;
    result.hidden = false;
    result.className = 'year-result is-visible' + (isError ? ' is-error' : '');
    result.setAttribute('role', isError ? 'alert' : 'status');
  }

  if (form && input && result) {
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var year = parseInt(input.value, 10);
      if (!year || String(year) !== String(input.value).replace(/\s/g, '') || year < 1900 || year > 2100) {
        input.setAttribute('aria-invalid', 'true');
        showResult('<p>请输入 1900—2100 之间的公历年份，例如 2006。</p>', true);
        input.focus();
        return;
      }
      input.removeAttribute('aria-invalid');
      var sign = findSign(year);
      if (!sign) { return; }
      showResult(
        '<div class="result-sign"><strong>' + sign.name + '</strong>' +
        '<span>' + year + ' 年 · 属' + sign.name + ' · 地支' + sign.branch + '</span>' +
        '<a href="' + sign.url + '">进入' + sign.name + '的故事 →</a></div>' +
        '<p>' + sign.hourName + ' ' + sign.hour + ' · 地支属' + sign.element + '。这里按“春节换肖”的通俗算法计算；立春换肖等说法并存，春节或立春前后出生者可能存在不同结果。</p>'
      );
      if (window.SXJY_TOAST) { window.SXJY_TOAST('找到啦：' + year + ' 年属' + sign.name + '。'); }
    });
  }

  /* 星盘轻微跟随鼠标，作为“活起来”的细节 */
  var hero = document.querySelector('.home-hero');
  var wheel = document.getElementById('zodiacWheel');
  var fine = window.matchMedia ? window.matchMedia('(hover: hover) and (pointer: fine)') : null;
  if (hero && wheel && fine && fine.matches) {
    hero.addEventListener('mousemove', function (e) {
      if (document.documentElement.className.indexOf('reduce-motion') !== -1) { return; }
      var rect = hero.getBoundingClientRect();
      var x = (e.clientX - rect.left) / rect.width - .5;
      var y = (e.clientY - rect.top) / rect.height - .5;
      wheel.style.transform = 'translate3d(' + (x * 10).toFixed(2) + 'px,' + (y * 10).toFixed(2) + 'px,0)';
    });
    hero.addEventListener('mouseleave', function () { wheel.style.transform = ''; });
  }
}());
