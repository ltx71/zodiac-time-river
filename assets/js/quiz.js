/* 生肖试炼：10 道题的即时反馈测验 · 罗天祥 */
(function () {
  'use strict';
  var questions = window.ZODIAC_QUIZ || [];
  var startScreen = document.getElementById('quizStart');
  var playScreen = document.getElementById('quizPlay');
  var resultScreen = document.getElementById('quizResult');
  var startBtn = document.getElementById('quizStartBtn');
  var nextBtn = document.getElementById('quizNext');
  var restartBtn = document.getElementById('quizRestart');
  var shareBtn = document.getElementById('shareResult');
  var optionBox = document.getElementById('quizOptions');
  var questionNode = document.getElementById('quizQuestion');
  var indexNode = document.getElementById('quizIndex');
  var scoreNode = document.getElementById('quizScore');
  var kickerNode = document.getElementById('quizKicker');
  var progressBar = document.getElementById('quizProgressBar');
  var feedback = document.getElementById('quizFeedback');
  var feedbackIcon = document.getElementById('feedbackIcon');
  var feedbackTitle = document.getElementById('feedbackTitle');
  var feedbackText = document.getElementById('feedbackText');
  var bestBox = document.getElementById('quizBest');
  var bestScoreNode = document.getElementById('quizBestScore');
  var shareStatus = document.getElementById('shareStatus');
  var index = 0;
  var score = 0;
  var answered = false;
  var wrong = [];
  var best = 0;

  var ranks = [
    { min: 10, title: '生肖通', desc: '十二只生灵的来处、性格与故事，你已经如数家珍。去集印册里把它们一一收好。' },
    { min: 8, title: '观兽人', desc: '你对生肖文化已经有相当扎实的了解，只差几处小细节。再走一遍图谱，会更稳。' },
    { min: 6, title: '寻肖者', desc: '你已经能认出大多数生肖的线索。下一步，去读读它们各自的传说与成语。' },
    { min: 0, title: '初识灵兽', desc: '十二只动物刚刚向你打开门。别急，从图谱开始，一肖一肖地认识它们。' }
  ];

  function getBest() {
    try { return parseInt(window.localStorage.getItem('sxjy:quizBest') || '0', 10) || 0; }
    catch (err) { return 0; }
  }

  function setBest(value) {
    try { window.localStorage.setItem('sxjy:quizBest', String(value)); }
    catch (err) { /* 隐私模式或 file:// 限制时不影响答题 */ }
  }

  function showScreen(screen) {
    startScreen.hidden = screen !== 'start';
    playScreen.hidden = screen !== 'play';
    resultScreen.hidden = screen !== 'result';
  }

  function renderQuestion() {
    var q = questions[index];
    answered = false;
    questionNode.textContent = q.q;
    indexNode.textContent = String(index + 1);
    scoreNode.textContent = String(score);
    kickerNode.textContent = 'QUESTION ' + (index + 1 < 10 ? '0' : '') + (index + 1);
    progressBar.style.width = ((index + 1) / questions.length * 100) + '%';
    feedback.hidden = true;
    feedback.className = 'quiz-feedback';
    nextBtn.disabled = true;
    nextBtn.querySelector('span').textContent = index === questions.length - 1 ? '查看结果' : '下一题';
    optionBox.innerHTML = '';
    var letters = ['A', 'B', 'C', 'D'];
    for (var i = 0; i < q.options.length; i++) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'quiz-option';
      btn.setAttribute('data-index', String(i));
      btn.innerHTML = '<span class="quiz-option-letter">' + letters[i] + '</span><span>' + q.options[i] + '</span>';
      btn.addEventListener('click', function () {
        answer(parseInt(this.getAttribute('data-index'), 10));
      });
      optionBox.appendChild(btn);
    }
    setTimeout(function () { nextBtn.focus(); }, 0);
  }

  function answer(choice) {
    if (answered) { return; }
    answered = true;
    var q = questions[index];
    var options = optionBox.querySelectorAll('.quiz-option');
    for (var i = 0; i < options.length; i++) {
      options[i].disabled = true;
      if (i === q.answer) { options[i].className += ' is-correct'; }
      if (i === choice && choice !== q.answer) { options[i].className += ' is-wrong'; }
    }
    var correct = choice === q.answer;
    if (correct) {
      score++;
      scoreNode.textContent = String(score);
      feedback.className = 'quiz-feedback';
      feedbackIcon.textContent = '✓';
      feedbackTitle.textContent = '回答正确';
      feedbackText.textContent = q.explain;
    } else {
      feedback.className = 'quiz-feedback is-wrong';
      feedbackIcon.textContent = '×';
      feedbackTitle.textContent = '回答错误 · 正确答案是 ' + ['A', 'B', 'C', 'D'][q.answer];
      feedbackText.textContent = q.explain;
      wrong.push({ q: q.q, right: q.options[q.answer], explain: q.explain });
    }
    feedback.hidden = false;
    nextBtn.disabled = false;
    nextBtn.focus();
  }

  function finish() {
    var percent = Math.round(score / questions.length * 100);
    var rank = ranks[0];
    for (var i = 0; i < ranks.length; i++) {
      if (score >= ranks[i].min) { rank = ranks[i]; break; }
    }
    document.getElementById('resultScore').textContent = String(score);
    document.getElementById('resultTitle').textContent = rank.title;
    document.getElementById('resultDesc').textContent = rank.desc;
    document.getElementById('resultRight').textContent = String(score);
    document.getElementById('resultWrong').textContent = String(questions.length - score);
    best = getBest();
    if (score > best) { best = score; setBest(best); }
    document.getElementById('resultBest').textContent = String(best);
    document.getElementById('resultKicker').textContent = 'TRIAL COMPLETE · ' + percent + '%';
    var review = document.getElementById('resultReview');
    review.innerHTML = '';
    if (!wrong.length) {
      review.innerHTML = '<div class="result-review-item is-right"><span>✓</span><p>全部答对。十二只生灵的故事，你已经读得很熟。</p></div>';
    } else {
      for (var j = 0; j < wrong.length; j++) {
        review.innerHTML += '<div class="result-review-item"><span>×</span><p><b>' + wrong[j].q + '</b><br>正确答案：' + wrong[j].right + '<br>' + wrong[j].explain + '</p></div>';
      }
    }
    showScreen('result');
    if (shareStatus) { shareStatus.textContent = ''; }
    window.setTimeout(function () { restartBtn.focus(); }, 80);
  }

  function startQuiz() {
    index = 0;
    score = 0;
    wrong = [];
    scoreNode.textContent = '0';
    showScreen('play');
    renderQuestion();
  }

  if (startBtn) {
    startBtn.addEventListener('click', startQuiz);
  }
  if (nextBtn) {
    nextBtn.addEventListener('click', function () {
      if (nextBtn.disabled) { return; }
      if (index >= questions.length - 1) { finish(); return; }
      index++;
      renderQuestion();
    });
  }
  if (restartBtn) {
    restartBtn.addEventListener('click', startQuiz);
  }

  document.addEventListener('keydown', function (e) {
    if (playScreen.hidden || answered) { return; }
    var map = { '1': 0, '2': 1, '3': 2, '4': 3, 'a': 0, 'b': 1, 'c': 2, 'd': 3, 'A': 0, 'B': 1, 'C': 2, 'D': 3 };
    if (Object.prototype.hasOwnProperty.call(map, e.key)) {
      e.preventDefault();
      answer(map[e.key]);
    }
  });

  if (shareBtn) {
    shareBtn.addEventListener('click', function () {
      var rankTitle = document.getElementById('resultTitle').textContent;
      var text = '我在《十二生肖·灵兽星河》的生肖试炼中答对 ' + score + ' / ' + questions.length + ' 题，获得「' + rankTitle + '」称号。来认识十二只生肖动物：' + (window.ZODIAC_APP ? window.ZODIAC_APP.repo : '');
      function done(ok) {
        if (shareStatus) { shareStatus.textContent = ok ? '成绩文字已复制到剪贴板。' : '复制失败，已为你打开手动复制窗口。'; }
        if (!ok) { window.prompt('复制以下文字：', text); }
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { legacyCopy(text, done); });
      } else {
        legacyCopy(text, done);
      }
    });
  }

  function legacyCopy(text, callback) {
    var area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', 'readonly');
    area.style.position = 'fixed';
    area.style.left = '-9999px';
    document.body.appendChild(area);
    area.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
    document.body.removeChild(area);
    callback(ok);
  }

  best = getBest();
  if (best > 0 && bestBox && bestScoreNode) {
    bestScoreNode.textContent = String(best);
    bestBox.hidden = false;
  }
}());
