window.LessonEngine = (() => {
  let current = null;
  let index = 0;
  let correct = 0;
  let answered = false;
  let selectedWords = [];

  const modal = () => document.getElementById("lessonModal");
  const content = () => document.getElementById("lessonContent");

  async function start(lessonId) {
    try {
      const response = await fetch(`/api/lessons/${lessonId}`);
      if (!response.ok) throw new Error("Lesson data could not be loaded.");
      current = await response.json();
      index = 0; correct = 0; answered = false; selectedWords = [];
      modal().classList.remove("hidden");
      renderQuestion();
    } catch (err) {
      Gamification.toast(err.message + " Try again.");
    }
  }

  function close() {
    modal().classList.add("hidden");
    current = null;
  }

  function renderQuestion() {
    if (!current) return;
    answered = false;
    selectedWords = [];
    const q = current.questions[index];
    const pct = Math.round((index / current.questions.length) * 100);
    document.getElementById("lessonProgressBar").style.width = `${pct}%`;
    document.getElementById("lessonHearts").textContent = document.getElementById("heartsValue").textContent;

    let body = "";
    if (q.type === "vocabulary" || q.type === "multiple_choice" || q.type === "listening") {
      body = `
        <div class="question-type">${q.type.replace("_"," ")}</div>
        <div class="question-title">${q.prompt}</div>
        <div class="question-hint">${q.hint || "Choose the best answer."}</div>
        ${q.type === "listening" ? `<button class="secondary-btn" id="playAudio">▶ Play audio</button>` : ""}
        <div class="options">${q.options.map((o,i) => `<button class="option-btn" data-option="${i}">${o}</button>`).join("")}</div>
      `;
    } else if (q.type === "sentence_builder") {
      body = `
        <div class="question-type">sentence builder</div>
        <div class="question-title">${q.prompt}</div>
        <div class="word-bank" id="selectedWords"></div>
        <div class="word-bank" id="wordBank">${shuffle(q.options).map((o,i) => `<button class="word-chip" data-word="${escapeAttr(o)}" data-index="${i}">${o}</button>`).join("")}</div>
        <button class="secondary-btn" id="clearWords">Clear</button>
      `;
    } else if (q.type === "speaking") {
      body = `
        <div class="question-type">speaking</div>
        <div class="question-title center">${q.prompt}</div>
        <div class="center"><button class="secondary-btn" id="speakTarget">🔊 Hear target</button></div>
        <button class="speak-big" id="micButton" aria-label="Start microphone">🎙️</button>
        <div class="center" id="speechStatus">Tap the microphone and say the phrase.</div>
        <div id="speechResult" class="feedback hidden"></div>
      `;
    } else {
      body = `<div class="empty">This exercise type is unavailable.</div>`;
    }

    content().innerHTML = `
      ${body}
      <div id="feedback" class="feedback hidden"></div>
      <div class="lesson-actions">
        <button class="primary-btn" id="checkAnswer">Check</button>
      </div>
    `;

    bindQuestion(q);
  }

  function bindQuestion(q) {
    if (q.type === "listening") {
      document.getElementById("playAudio")?.addEventListener("click", () => speakText(q.audio_text || q.expected, current.speech_code));
    }
    if (q.type === "vocabulary" || q.type === "multiple_choice" || q.type === "listening") {
      document.querySelectorAll(".option-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          if (answered) return;
          document.querySelectorAll(".option-btn").forEach(x => x.classList.remove("selected"));
          btn.classList.add("selected");
          btn.dataset.answer = btn.textContent;
        });
      });
    }
    if (q.type === "sentence_builder") {
      document.querySelectorAll(".word-chip").forEach(btn => {
        btn.addEventListener("click", () => {
          if (answered) return;
          selectedWords.push(btn.textContent);
          btn.disabled = true;
          document.getElementById("selectedWords").innerHTML = selectedWords.map((w,i) => `<span class="word-chip" data-selected="${i}">${w}</span>`).join("");
        });
      });
      document.getElementById("clearWords")?.addEventListener("click", () => {
        selectedWords = [];
        document.querySelectorAll(".word-chip").forEach(b => b.disabled = false);
        document.getElementById("selectedWords").innerHTML = "";
      });
    }
    if (q.type === "speaking") {
      document.getElementById("speakTarget")?.addEventListener("click", () => speakText(q.expected, current.speech_code));
      document.getElementById("micButton")?.addEventListener("click", () => startSpeech(q));
    }
    document.getElementById("checkAnswer")?.addEventListener("click", () => check(q));
  }

  function startSpeech(q) {
    const status = document.getElementById("speechStatus");
    if (!LingoSpeech.supported()) {
      status.textContent = "Speech recognition is not supported here. Use “Hear target” and type the phrase instead.";
      document.getElementById("checkAnswer").disabled = false;
      document.getElementById("checkAnswer").dataset.speechFallback = "true";
      return;
    }
    status.textContent = "Listening…";
    LingoSpeech.listen(current.speech_code, (transcript, confidence) => {
      status.textContent = `Heard: “${transcript}”`;
      const result = document.getElementById("speechResult");
      result.classList.remove("hidden");
      result.innerHTML = `<strong>Confidence: ${confidence}%</strong><br>Compare your pronunciation with the target and check your answer.`;
      document.getElementById("checkAnswer").dataset.speechAnswer = transcript;
    }, msg => {
      status.textContent = msg;
    }, () => {
      if (status.textContent === "Listening…") status.textContent = "Tap the microphone to try again.";
    });
  }

  async function check(q) {
    if (answered) {
      next();
      return;
    }
    let answer = "";
    if (q.type === "sentence_builder") {
      answer = selectedWords.join(" ");
    } else if (q.type === "speaking") {
      answer = document.getElementById("checkAnswer").dataset.speechAnswer || "";
      if (!answer) {
        const fallback = prompt("Speech recognition is unavailable. Type what you want to check:");
        answer = fallback || "";
      }
    } else {
      answer = document.querySelector(".option-btn.selected")?.textContent || "";
    }

    if (!answer) {
      Gamification.toast("Choose or enter an answer first.");
      return;
    }

    try {
      const res = await fetch("/api/answer", {
        method: "POST", headers: {"Content-Type":"application/json"},
        body: JSON.stringify({question_id:q.id, answer})
      });
      if (!res.ok) throw new Error("Answer could not be saved.");
      const result = await res.json();
      answered = true;
      if (result.correct) correct++;
      showFeedback(result, q);
      document.getElementById("checkAnswer").textContent = index === current.questions.length - 1 ? "Finish lesson" : "Continue";
      document.getElementById("checkAnswer").onclick = next;
      Gamification.renderTop(result.stats, current);
      document.getElementById("lessonHearts").textContent = result.hearts;
    } catch (err) {
      Gamification.toast(err.message);
    }
  }

  function showFeedback(result, q) {
    const feedback = document.getElementById("feedback");
    feedback.className = `feedback ${result.correct ? "good" : "bad"}`;
    feedback.classList.remove("hidden");
    feedback.innerHTML = result.correct
      ? `✓ <strong>Correct!</strong> +${result.xp_gained} XP`
      : `↺ <strong>Not quite.</strong> Correct answer: <strong>${result.expected}</strong>`;
    document.querySelectorAll(".option-btn").forEach(btn => {
      if (btn.textContent.trim() === result.expected.trim()) btn.classList.add("correct");
    });
  }

  async function next() {
    if (index < current.questions.length - 1) {
      index++;
      renderQuestion();
      return;
    }
    const accuracy = Math.round((correct / current.questions.length) * 100);
    try {
      const res = await fetch("/api/lesson/complete", {
        method: "POST", headers: {"Content-Type":"application/json"},
        body: JSON.stringify({lesson_id:current.id, accuracy})
      });
      if (!res.ok) throw new Error("Lesson completion could not be saved.");
      const data = await res.json();
      Gamification.renderTop(data.stats, current);
      content().innerHTML = `
        <div class="center">
          <div style="font-size:64px">🌟</div>
          <div class="eyebrow">Lesson complete</div>
          <h2 id="lessonTitle">Nice trail work!</h2>
          <p>You finished with <strong>${accuracy}%</strong> accuracy.</p>
          <div class="grid-3" style="margin-top:24px">
            <div class="card stat-card"><strong>+${data.xp_gained}</strong><small>XP earned</small></div>
            <div class="card stat-card"><strong>+${data.coins_gained}</strong><small>coins earned</small></div>
            <div class="card stat-card"><strong>🔥 ${data.streak}</strong><small>day streak</small></div>
          </div>
          <button class="primary-btn" id="doneLesson" style="margin-top:25px">Back to learning</button>
        </div>`;
      document.getElementById("lessonProgressBar").style.width = "100%";
      document.getElementById("doneLesson").onclick = () => {
        close();
        window.App.loadView("dashboard");
      };
    } catch (err) {
      Gamification.toast(err.message);
    }
  }

  function shuffle(arr) {
    return [...arr].sort(() => Math.random() - 0.5);
  }
  function escapeAttr(s) {
    return String(s).replace(/"/g, "&quot;");
  }

  return { start, close };
})();
