window.App = (() => {
  const root = document.getElementById("viewRoot");
  let dashboardData = null;
  let languages = [];

  async function api(url, options) {
    try {
      const res = await fetch(url, options);
      if (!res.ok) throw new Error(`Request failed (${res.status})`);
      setOnline(true);
      return await res.json();
    } catch (err) {
      setOnline(false);
      throw err;
    }
  }

  function setOnline(online) {
    document.getElementById("offlineBanner")?.classList.toggle("hidden", online);
    const dot = document.getElementById("networkDot");
    const text = document.getElementById("networkText");
    if (dot) dot.style.background = online ? "var(--accent)" : "var(--danger)";
    if (text) text.textContent = online ? "Ready" : "Offline";
  }

  async function init() {
    bindNav();
    document.getElementById("closeLesson").addEventListener("click", () => LessonEngine.close());
    document.getElementById("mobileMenu").addEventListener("click", () => document.querySelector(".sidebar").classList.toggle("open"));
    window.addEventListener("online", () => setOnline(true));
    window.addEventListener("offline", () => setOnline(false));

    try {
      languages = await api("/api/languages");
      dashboardData = await api("/api/dashboard");
      applyTheme(dashboardData.user.theme);
      Gamification.renderTop(dashboardData.stats, dashboardData.user);
      await loadView("dashboard");
    } catch (err) {
      root.innerHTML = `<div class="card empty"><h2>Welcome to LingoTrail</h2><p>${err.message}. Make sure the Flask server is running.</p><button class="primary-btn" onclick="location.reload()">Retry</button></div>`;
    }
  }

  function bindNav() {
    document.querySelectorAll(".nav-item[data-view]").forEach(btn => {
      btn.addEventListener("click", () => loadView(btn.dataset.view));
    });
  }

  async function loadView(view) {
    document.querySelectorAll(".nav-item[data-view]").forEach(b => b.classList.toggle("active", b.dataset.view === view));
    document.querySelector(".sidebar")?.classList.remove("open");
    root.innerHTML = `<div class="card empty">Loading…</div>`;
    try {
      if (view === "dashboard") await dashboard();
      else if (view === "learn") await learningPath();
      else if (view === "practice") await practice();
      else if (view === "progress") await progress();
      else if (view === "profile") await profile();
      else if (view === "settings") await settings();
    } catch (err) {
      root.innerHTML = `<div class="card empty"><h2>Something went wrong</h2><p>${err.message}</p><button class="primary-btn" onclick="App.loadView('${view}')">Retry</button></div>`;
    }
  }

  async function refreshDashboard() {
    dashboardData = await api("/api/dashboard");
    Gamification.renderTop(dashboardData.stats, dashboardData.user);
  }

  async function dashboard() {
    await refreshDashboard();
    const d = dashboardData;
    const level = Gamification.levelFromXP(d.stats.xp);
    const firstIncomplete = findNextLesson(d.units);
    root.innerHTML = `
      <div class="hero">
        <div class="card hero-card">
          <div><div class="eyebrow">${d.user.emoji} ${d.user.language_name} · ${d.course?.level_name || "Beginner"}</div>
          <h1>Welcome back, ${escapeHtml(d.user.username)}.</h1>
          <p>Keep your trail moving with one focused lesson today.</p></div>
          <div>
            <div class="section-head"><span style="color:var(--muted);font-size:12px">Level ${level.level}</span><strong>${level.current}/${level.next} XP</strong></div>
            <div class="progress-track"><div class="progress-fill" style="width:${level.percent}%"></div></div>
            <button class="primary-btn" id="continueBtn" style="margin-top:18px">${firstIncomplete ? "Continue Learning →" : "Review a Lesson →"}</button>
          </div>
        </div>
        <div class="card metric-card">
          <div><div class="eyebrow">Today's goal</div><div class="metric-big">${Math.round(d.stats.daily_goal_progress)}%</div><p>${d.stats.daily_goal_progress >= 100 ? "Goal complete — excellent!" : "A short session is enough to move the needle."}</p></div>
          <div class="progress-track"><div class="progress-fill" style="width:${d.stats.daily_goal_progress}%"></div></div>
        </div>
      </div>

      <div class="grid-4">
        <div class="card stat-card"><div class="icon">⚡</div><strong>${d.stats.xp}</strong><small>XP</small></div>
        <div class="card stat-card"><div class="icon">🔥</div><strong>${d.stats.streak}</strong><small>day streak</small></div>
        <div class="card stat-card"><div class="icon">♥</div><strong>${d.stats.hearts}</strong><small>hearts</small></div>
        <div class="card stat-card"><div class="icon">🪙</div><strong>${d.stats.coins}</strong><small>coins</small></div>
      </div>

      <div class="section">
        <div class="section-head"><div><h2>Recommended next</h2><p>One small step from your current path.</p></div><button class="secondary-btn" id="pathBtn">View path</button></div>
        <div class="card unit">
          <div class="unit-head"><div><div class="unit-label">Unit 1</div><h2>${d.units[0]?.title || "Greetings"}</h2></div><span>${d.units[0]?.description || ""}</span></div>
          <div class="lesson-nodes">${(d.units[0]?.lessons || []).map((l,i) => lessonButton(l,i)).join("")}</div>
        </div>
      </div>

      <div class="section">
        <div class="section-head"><div><h2>Achievements</h2><p>Collect milestones as you learn.</p></div></div>
        <div class="achievement-row">${d.achievements.slice(0,6).map(a => achievementCard(a)).join("")}</div>
      </div>
    `;
    document.getElementById("continueBtn")?.addEventListener("click", () => firstIncomplete ? LessonEngine.start(firstIncomplete.id) : loadView("learn"));
    document.getElementById("pathBtn")?.addEventListener("click", () => loadView("learn"));
    bindLessonButtons();
  }

  function lessonButton(l, i) {
    return `<button class="lesson-node ${l.completed ? "done" : ""}" data-lesson="${l.id}" ${!l.completed && i > 0 ? "" : ""}>
      <div class="node-number">${l.completed ? "✓" : i + 1}</div><strong>${l.title}</strong><div style="color:var(--muted);font-size:12px;margin-top:6px">${l.lesson_type.replace("_"," ")}</div>
    </button>`;
  }

  function bindLessonButtons() {
    document.querySelectorAll("[data-lesson]").forEach(btn => btn.addEventListener("click", () => LessonEngine.start(btn.dataset.lesson)));
  }

  async function learningPath() {
    const courses = await api("/api/courses");
    const beginner = courses.find(c => c.level_name === "Beginner") || courses[0];
    const units = beginner ? await api(`/api/units/${beginner.id}`) : [];
    root.innerHTML = `
      <div class="section-head"><div><div class="eyebrow">${dashboardData?.user?.emoji || "🌎"} Learning Path</div><h1>Build your trail</h1><p>Lessons unlock through practice. You can revisit completed skills anytime.</p></div></div>
      <div class="path">${units.map((u,ui) => `
        <div class="card unit">
          <div class="unit-head"><div><div class="unit-label">Unit ${ui+1}</div><h2>${u.title}</h2><p>${u.description}</p></div><span>${u.lessons.filter(x=>x.completed).length}/${u.lessons.length}</span></div>
          <div class="lesson-nodes">${u.lessons.map((l,i) => lessonButton(l,i)).join("")}</div>
        </div>`).join("")}</div>
    `;
    bindLessonButtons();
  }

  async function practice() {
    const d = await api("/api/dashboard");
    const phrases = [
      ["✈️","Airport","Practice practical travel language."],
      ["🍜","Food","Order, ask prices and describe preferences."],
      ["🏨","Hotel","Check in, ask for help and handle checkout."],
      ["🛍️","Shopping","Practice prices, sizes, colors and payment."],
      ["🚆","Travel","Ask directions and navigate transportation."],
      ["💬","Daily Conversation","Build natural everyday exchanges."]
    ];
    root.innerHTML = `
      <div class="section-head"><div><div class="eyebrow">Practice Lab</div><h1>Train what you need</h1><p>Topic practice keeps your language connected to real situations.</p></div></div>
      <div class="topic-grid">${phrases.map(x => `<div class="card topic-card" data-topic="${x[1]}"><div class="topic-icon">${x[0]}</div><h2>${x[1]}</h2><p>${x[2]}</p><button class="secondary-btn">Explore</button></div>`).join("")}</div>
      <div class="section card unit">
        <h2>Quick review</h2><p>Words you have missed are intentionally shown more often by the spaced-review tracker.</p>
        <button class="primary-btn" id="reviewBtn">Review recent skills</button>
      </div>
    `;
    document.querySelectorAll("[data-topic]").forEach(card => card.addEventListener("click", () => Gamification.toast(`${card.dataset.topic} practice is ready — start with a lesson from your path.`)));
    document.getElementById("reviewBtn").addEventListener("click", () => loadView("learn"));
  }

  async function progress() {
    const data = await ProgressView.load();
    root.innerHTML = ProgressView.render(data);
  }

  async function profile() {
    const d = await api("/api/dashboard");
    const level = Gamification.levelFromXP(d.stats.xp);
    root.innerHTML = `
      <div class="section-head"><div><div class="eyebrow">Profile</div><h1>Your learner profile</h1></div></div>
      <div class="card profile-card">
        <div class="avatar">${d.user.emoji}</div>
        <div><h2>${escapeHtml(d.user.username)}</h2><p>${d.user.language_name} · ${d.course?.level_name || "Beginner"}</p><span class="eyebrow">Level ${level.level}</span></div>
      </div>
      <div class="section grid-3">
        <div class="card stat-card"><strong>${d.stats.xp}</strong><small>XP</small></div>
        <div class="card stat-card"><strong>${d.stats.streak}</strong><small>streak</small></div>
        <div class="card stat-card"><strong>${d.stats.lessons_completed}</strong><small>lessons completed</small></div>
      </div>
      <div class="section card unit"><h2>Learning goal</h2><p>Keep a consistent daily rhythm rather than chasing perfect sessions.</p><div class="progress-track"><div class="progress-fill" style="width:${d.stats.daily_goal_progress}%"></div></div></div>
    `;
  }

  async function settings() {
    const d = await api("/api/dashboard");
    root.innerHTML = `
      <div class="section-head"><div><div class="eyebrow">Settings</div><h1>Make LingoTrail yours</h1><p>Your choices are saved to SQLite.</p></div></div>
      <div class="settings-grid">
        <div class="card setting"><div><strong>Learning language</strong><div style="color:var(--muted);font-size:12px">Choose your active course.</div></div>
          <select id="languageSelect">${languages.map(l => `<option value="${l.id}" ${l.id === d.user.selected_language_id ? "selected" : ""}>${l.emoji} ${l.name}</option>`).join("")}</select>
        </div>
        <div class="card setting"><div><strong>Daily goal</strong><div style="color:var(--muted);font-size:12px">Target XP-like lesson effort.</div></div><input id="goalInput" type="number" min="5" max="120" value="${d.user.daily_goal}"></div>
        <div class="card setting"><div><strong>Sound</strong><div style="color:var(--muted);font-size:12px">Enable pronunciation playback.</div></div><button class="secondary-btn" id="soundBtn">${d.user.sound_enabled ? "On" : "Off"}</button></div>
        <div class="card setting"><div><strong>Notifications</strong><div style="color:var(--muted);font-size:12px">Reminder preference.</div></div><button class="secondary-btn" id="notifBtn">${d.user.notifications_enabled ? "On" : "Off"}</button></div>
        <div class="card setting"><div><strong>Appearance</strong><div style="color:var(--muted);font-size:12px">Switch between dark and light themes.</div></div><button class="secondary-btn" id="themeBtn">${d.user.theme === "dark" ? "Dark" : "Light"}</button></div>
        <div class="card setting"><div><strong>Reset progress</strong><div style="color:var(--muted);font-size:12px">This removes saved learning progress.</div></div><button class="danger-btn" id="resetBtn">Reset</button></div>
      </div>
    `;
    let sound = !!d.user.sound_enabled, notif = !!d.user.notifications_enabled, theme = d.user.theme;
    document.getElementById("languageSelect").addEventListener("change", async e => {
      await api("/api/user/language", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({language_id:Number(e.target.value)})});
      Gamification.toast("Language changed.");
      await loadView("dashboard");
    });
    document.getElementById("goalInput").addEventListener("change", async e => {
      await api("/api/progress",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({daily_goal:Number(e.target.value)})});
      Gamification.toast("Daily goal saved.");
    });
    document.getElementById("soundBtn").addEventListener("click", async () => {
      sound=!sound; document.getElementById("soundBtn").textContent=sound?"On":"Off";
      await saveSetting({sound_enabled:sound});
    });
    document.getElementById("notifBtn").addEventListener("click", async () => {
      notif=!notif; document.getElementById("notifBtn").textContent=notif?"On":"Off";
      await saveSetting({notifications_enabled:notif});
    });
    document.getElementById("themeBtn").addEventListener("click", async () => {
      theme=theme==="dark"?"light":"dark"; applyTheme(theme); document.getElementById("themeBtn").textContent=theme==="dark"?"Dark":"Light";
      await saveSetting({theme});
    });
    document.getElementById("resetBtn").addEventListener("click", async () => {
      if (!confirm("Reset all LingoTrail progress? This cannot be undone.")) return;
      await api("/api/reset",{method:"POST"});
      Gamification.toast("Progress reset.");
      await loadView("dashboard");
    });
  }

  async function saveSetting(payload) {
    try { await api("/api/progress",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)}); }
    catch(e) { Gamification.toast(e.message); }
  }

  function findNextLesson(units) {
    for (const u of units || []) {
      const next = u.lessons.find(l => !l.completed);
      if (next) return next;
    }
    return units?.[0]?.lessons?.[0] || null;
  }

  function achievementCard(a) {
    return `<div class="achievement ${a.earned_at ? "" : "locked"}"><div class="badge">${a.icon}</div><strong>${a.title}</strong><small>${a.description}</small></div>`;
  }

  function applyTheme(theme) {
    document.body.classList.toggle("light", theme === "light");
    localStorage.setItem("lingotrail-theme", theme);
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  }

  document.addEventListener("DOMContentLoaded", init);
  return { loadView };
})();
