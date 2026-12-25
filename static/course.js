/* The AI Odyssey course page: shows one module at a time and marks the quizzes.
   Scores stay in this browser, separately for each signed-in user. */
(function () {
  "use strict";
  var KEY = "ai-odyssey-course-" + document.body.dataset.user;
  var all = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var byId = function (id) { return document.getElementById(id); };
  var quizzes = all("[data-quiz]");
  var state = load();

  function load() {
    var saved = null;
    try { saved = JSON.parse(localStorage.getItem(KEY)); } catch (e) { /* storage blocked or damaged */ }
    var mod = saved && saved.mod >= 1 && saved.mod <= quizzes.length ? Math.floor(saved.mod) : 1;
    return { mod: mod, ans: (saved && saved.ans) || {} };
  }

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* works without saving */ }
  }

  function drawQuestion(card) {
    var right = Number(card.dataset.answer);
    var chosen = state.ans[card.dataset.question];
    var answered = chosen !== undefined;
    all(".opt", card).forEach(function (btn, i) {
      btn.classList.toggle("is-right", answered && i === right);
      btn.classList.toggle("is-wrong", answered && i === chosen && i !== right);
      btn.classList.toggle("is-dim", answered && i !== right && i !== chosen);
      btn.setAttribute("aria-disabled", answered ? "true" : "false");
    });
    var verdict = card.querySelector("[data-verdict]");
    verdict.textContent = chosen === right ? "Correct." : "Not quite.";
    verdict.className = chosen === right ? "v-right" : "v-wrong";
    card.querySelector(".why").hidden = !answered;
    return { answered: answered, correct: chosen === right };
  }

  function drawLog(answered, correct, total) {
    var title, msg;
    if (answered === 0) {
      title = "Your journey starts here";
      msg = "Answer the checkpoint quiz at the end of each module. Your scores collect here so you can see how far you have travelled.";
    } else if (answered < total) {
      title = "Journey in progress";
      msg = "You have answered " + answered + " of " + total + " questions. " + (total - answered) + " to go before you complete the Odyssey.";
    } else if (correct >= 20) {
      title = "Odyssey complete: outstanding";
      msg = "You scored " + correct + " out of " + total + ". You now understand where AI came from, how it works and where it is heading. Keep exploring.";
    } else if (correct >= 14) {
      title = "Odyssey complete: well done";
      msg = "You scored " + correct + " out of " + total + ". Revisit any module marked below to sharpen the ideas that slipped past.";
    } else {
      title = "Odyssey complete: keep going";
      msg = "You scored " + correct + " out of " + total + ". Every expert started as a beginner. Retake a few modules and watch your score climb.";
    }
    byId("log-title").textContent = title;
    byId("log-msg").textContent = msg;
    byId("log-correct").textContent = correct;
    byId("log-answered").textContent = answered;
    byId("log-bar").style.width = Math.round(answered / total * 100) + "%";
  }

  function draw() {
    var allAnswered = 0, allCorrect = 0, allTotal = 0;
    all("[data-module]").forEach(function (el) { el.hidden = Number(el.dataset.module) !== state.mod; });
    quizzes.forEach(function (quiz) {
      var n = quiz.dataset.quiz;
      var cards = all(".qcard", quiz);
      var a = 0, c = 0, t = cards.length;
      cards.forEach(function (card) {
        var r = drawQuestion(card);
        if (r.answered) { a++; if (r.correct) c++; }
      });
      var done = a === t;
      quiz.querySelector("[data-score]").textContent =
        a === 0 ? t + " questions" : done ? c + " / " + t + " correct" : a + " of " + t + " answered";
      quiz.querySelector("[data-retake]").hidden = a === 0;
      document.querySelector('[data-status="' + n + '"]').textContent = done ? c + "/" + t : a ? a + "/" + t + " …" : "";
      document.querySelector('[data-log="' + n + '"]').textContent = done ? c + " / " + t + " correct" : a ? "in progress" : "not started";
      all('.rail-btn[data-open="' + n + '"]').forEach(function (btn) {
        var active = Number(n) === state.mod;
        btn.classList.toggle("is-active", active);
        btn.classList.toggle("is-done", done);
        if (btn.tagName === "BUTTON") btn.setAttribute("aria-pressed", active ? "true" : "false");
      });
      allAnswered += a; allCorrect += c; allTotal += t;
    });
    drawLog(allAnswered, allCorrect, allTotal);
  }

  document.addEventListener("click", function (e) {
    var opener = e.target.closest("[data-open]");
    var option = e.target.closest(".opt");
    var retake = e.target.closest("[data-retake]");
    if (opener) {
      state.mod = Number(opener.dataset.open);
    } else if (option) {
      var card = option.closest(".qcard");
      if (state.ans[card.dataset.question] !== undefined) return;
      state.ans[card.dataset.question] = all(".opt", card).indexOf(option);
    } else if (retake) {
      all(".qcard", retake.closest(".quiz")).forEach(function (q) { delete state.ans[q.dataset.question]; });
    } else {
      return;
    }
    save();
    draw();
  });

  draw();
})();
