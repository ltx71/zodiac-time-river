/* 生肖详情：今日灵感签 + 徽记轻微倾斜 · 罗天祥 */
(function () {
  'use strict';
  var button = document.getElementById('drawBlessing');
  var paper = document.getElementById('blessingPaper');
  var text = document.getElementById('blessingText');
  var extras = [
    '把今天最难的一件事，拆成三个小动作。',
    '向一个人表达具体的感谢，而不是笼统地说谢谢。',
    '给自己留一段没有屏幕的十分钟。',
    '把“等有空”改成“现在做五分钟”。',
    '先完成，再完美；先出发，再校准。',
    '把注意力放在能改变的那一小块事情上。',
    '今天少解释一点，多做一个具体的动作。',
    '允许自己慢半拍，但别停在原地。'
  ];
  var motionOff = function () {
    return document.documentElement.className.indexOf('reduce-motion') !== -1;
  };

  function typeText(node, value) {
    if (motionOff() || !window.requestAnimationFrame) {
      node.textContent = value;
      return;
    }
    node.textContent = '';
    var index = 0;
    function tick() {
      if (index <= value.length) {
        node.textContent = value.slice(0, index);
        index++;
        window.setTimeout(tick, 34);
      }
    }
    tick();
  }

  if (button && paper && text) {
    var original = paper.getAttribute('data-blessing') || text.textContent;
    button.addEventListener('click', function () {
      var pool = [original].concat(extras);
      var next = pool[Math.floor(Math.random() * pool.length)];
      if (motionOff()) {
        text.textContent = next;
      } else {
        paper.style.opacity = '0';
        paper.style.transform = 'rotate(-1deg) translateY(6px)';
        window.setTimeout(function () {
          typeText(text, next);
          paper.style.opacity = '1';
          paper.style.transform = '';
        }, 180);
      }
      button.blur();
    });
  }

  /* 徽记跟随指针轻微倾斜，移动端自动跳过 */
  var stage = document.querySelector('[data-tilt]');
  var fine = window.matchMedia ? window.matchMedia('(hover: hover) and (pointer: fine)') : null;
  if (stage && fine && fine.matches) {
    stage.addEventListener('mousemove', function (e) {
      if (motionOff()) { return; }
      var rect = stage.getBoundingClientRect();
      var x = (e.clientX - rect.left) / rect.width - .5;
      var y = (e.clientY - rect.top) / rect.height - .5;
      stage.style.transform = 'perspective(900px) rotateX(' + (-y * 7).toFixed(2) + 'deg) rotateY(' + (x * 7).toFixed(2) + 'deg)';
    });
    stage.addEventListener('mouseleave', function () { stage.style.transform = ''; });
  }
}());
