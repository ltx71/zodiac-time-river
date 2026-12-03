/* 合肖盘：传统生肖关系的可视化互动 · 罗天祥
   仅展示民俗说法，不构成性格判断、婚配建议或任何决策依据。 */
(function () {
  'use strict';
  var data = window.ZODIAC_DATA || [];
  var relations = (window.ZODIAC_APP && window.ZODIAC_APP.relations) || { liuhe: [], sanhe: [], chong: [], hai: [] };
  var selectA = document.getElementById('signA');
  var selectB = document.getElementById('signB');
  var signA = document.getElementById('matchSignA');
  var signB = document.getElementById('matchSignB');
  var result = document.getElementById('matchResult');
  var resultTitle = document.getElementById('matchResultTitle');
  var resultText = document.getElementById('matchResultText');
  var resultKicker = document.getElementById('matchResultKicker');
  var resultLinks = document.getElementById('matchResultLinks');
  var randomBtn = document.getElementById('matchRandom');

  function byId(id) {
    for (var i = 0; i < data.length; i++) { if (data[i].id === id) { return data[i]; } }
    return null;
  }

  function pairIn(list, a, b) {
    for (var i = 0; i < list.length; i++) {
      if ((list[i][0] === a && list[i][1] === b) || (list[i][0] === b && list[i][1] === a)) { return true; }
    }
    return false;
  }

  function inTriple(list, a, b) {
    for (var i = 0; i < list.length; i++) {
      if (list[i].indexOf(a) !== -1 && list[i].indexOf(b) !== -1) { return true; }
    }
    return false;
  }

  function relationOf(a, b) {
    if (a.id === b.id) {
      return {
        type: '同肖',
        kicker: 'MIRROR / 同一只生灵',
        text: '同一生肖，像镜中相望。传统关系表在这里没有“配对”可讲，倒可以把它理解为：同一个文化意象的两面。',
        note: '同一生肖 · 仅作文化展示'
      };
    }
    if (pairIn(relations.liuhe, a.id, b.id)) {
      return {
        type: '六合',
        kicker: 'LIUHE / 传统六合',
        text: a.name + '与' + b.name + '在传统六合说法中被视为一组配对，常被解释为互补与默契。它属于民俗星图，不是对人的判决。',
        note: '传统六合说法'
      };
    }
    if (inTriple(relations.sanhe, a.id, b.id)) {
      return {
        type: '三合',
        kicker: 'SANHE / 传统三合',
        text: a.name + '与' + b.name + '同属一个三合局，传统上被视为同向而行的一组，常用来描述协作与呼应。',
        note: '传统三合说法'
      };
    }
    if (pairIn(relations.chong, a.id, b.id)) {
      return {
        type: '相冲',
        kicker: 'CHONG / 传统六冲',
        text: a.name + '与' + b.name + '在十二地支方位上相对，传统称为“相冲”。它常被用来描述差异与张力，但差异并不等于不合。',
        note: '传统相冲说法'
      };
    }
    if (pairIn(relations.hai, a.id, b.id)) {
      return {
        type: '相害',
        kicker: 'HAI / 传统六害',
        text: a.name + '与' + b.name + '属于传统“六害”配对，民间用来描述相处中的摩擦。请把它当成一张文化地图，而不是人际结论。',
        note: '传统相害说法'
      };
    }
    return {
      type: '相望',
      kicker: 'NO DIRECT PAIR / 无直接配对',
      text: a.name + '与' + b.name + '在常见六合、三合、六冲、六害表中没有直接配对。它们各自守着自己的时辰，隔着星图相望。',
      note: '无直接传统关系'
    };
  }

  function paintSign(signEl, animal, order) {
    if (!signEl) { return; }
    signEl.style.setProperty('--accent', animal.accent);
    signEl.style.setProperty('--accent-rgb', animal.accentRgb);
    var orderEl = document.getElementById(order === 'a' ? 'matchOrderA' : 'matchOrderB');
    var branchEl = document.getElementById(order === 'a' ? 'matchBranchA' : 'matchBranchB');
    var charEl = document.getElementById(order === 'a' ? 'matchCharA' : 'matchCharB');
    var hourEl = document.getElementById(order === 'a' ? 'matchHourA' : 'matchHourB');
    var elementEl = document.getElementById(order === 'a' ? 'matchElementA' : 'matchElementB');
    if (orderEl) { orderEl.textContent = (animal.order < 10 ? '0' : '') + animal.order; }
    if (branchEl) { branchEl.textContent = animal.branch; }
    if (charEl) { charEl.textContent = animal.name; }
    if (hourEl) { hourEl.textContent = animal.hourName + ' · ' + animal.hour; }
    if (elementEl) { elementEl.textContent = animal.element; }
  }

  function update() {
    var a = byId(selectA.value);
    var b = byId(selectB.value);
    if (!a || !b) { return; }
    paintSign(signA, a, 'a');
    paintSign(signB, b, 'b');
    var rel = relationOf(a, b);
    resultKicker.textContent = rel.kicker;
    resultTitle.textContent = rel.type;
    resultText.textContent = rel.text;
    result.querySelector('.match-result-note').textContent = rel.note;
    resultLinks.innerHTML =
      '<a href="' + a.url + '">读' + a.name + '的故事</a>' +
      '<a href="' + b.url + '">读' + b.name + '的故事</a>';
    result.className = 'match-result';
    void result.offsetWidth;
    result.className = 'match-result is-swapping';
  }

  if (selectA && selectB) {
    selectA.addEventListener('change', update);
    selectB.addEventListener('change', update);
    update();
  }

  if (randomBtn) {
    randomBtn.addEventListener('click', function () {
      var first = Math.floor(Math.random() * data.length);
      var second = Math.floor(Math.random() * data.length);
      while (second === first) { second = Math.floor(Math.random() * data.length); }
      selectA.value = data[first].id;
      selectB.value = data[second].id;
      update();
    });
  }
}());
