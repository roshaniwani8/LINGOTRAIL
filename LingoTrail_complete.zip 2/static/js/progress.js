window.ProgressView = (() => {
  async function load() {
    const res = await fetch("/api/progress");
    if (!res.ok) throw new Error("Progress could not be loaded.");
    return res.json();
  }

  function render(data) {
    const { stats, user, achievements, recent_lessons } = data;
    const level = Gamification.levelFromXP(stats.xp);
    const earned = achievements.filter(a => a.earned_at);

    return `
      <div class="section-head">
        <div><div class="eyebrow">Progress</div><h1>Your trail so far</h1><p>Small sessions compound into real skill.</p></div>
      </div>
      <div class="grid-4">
        <div class="card stat-card"><div class="icon">⚡</div><strong>${stats.xp}</strong><small>Total XP</small></div>
        <div class="card stat-card"><div class="icon">📘</div><strong>${stats.lessons_completed}</strong><small>Lessons completed</small></div>
        <div class="card stat-card"><div class="icon">🎯</div><strong>${stats.accuracy}%</strong><small>Average accuracy</small></div>
        <div class="card stat-card"><div class="icon">🔥</div><strong>${stats.streak}</strong><small>Current streak</small></div>
      </div>
      <div class="section grid-3">
        <div class="card stat-card"><div class="icon">📚</div><strong>${stats.vocabulary_learned}</strong><small>Vocabulary learned</small></div>
        <div class="card stat-card"><div class="icon">🎙️</div><strong>${stats.speaking_practice}</strong><small>Speaking sessions</small></div>
        <div class="card stat-card"><div class="icon">🎧</div><strong>${stats.listening_practice}</strong><small>Listening sessions</small></div>
      </div>
      <div class="section card unit">
        <div class="section-head"><div><h2>Level ${level.level}</h2><p>${level.current} / ${level.next} XP toward the next level</p></div><strong>${level.percent}%</strong></div>
        <div class="progress-track"><div class="progress-fill" style="width:${level.percent}%"></div></div>
      </div>
      <div class="section">
        <div class="section-head"><div><h2>Achievements</h2><p>${earned.length} earned</p></div></div>
        <div class="achievement-row">
          ${achievements.map(a => `<div class="achievement ${a.earned_at ? "" : "locked"}"><div class="badge">${a.icon}</div><strong>${a.title}</strong><small>${a.description}</small></div>`).join("")}
        </div>
      </div>
      <div class="section card unit">
        <div class="section-head"><div><h2>Recent lessons</h2><p>Your latest completed sessions.</p></div></div>
        ${recent_lessons.length ? recent_lessons.map(x => `<div class="setting" style="border-top:1px solid var(--line)"><div><strong>${x.lesson_title}</strong><div style="color:var(--muted);font-size:12px">${x.unit_title}</div></div><strong>${Math.round(x.best_accuracy)}%</strong></div>`).join("") : `<div class="empty">Complete your first lesson and it will appear here.</div>`}
      </div>
    `;
  }

  return { load, render };
})();
