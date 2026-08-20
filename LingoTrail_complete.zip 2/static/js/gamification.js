window.Gamification = (() => {
  function renderTop(stats, user) {
    const set = (id, value) => {
      const el = document.getElementById(id);
      if (el) el.textContent = value;
    };
    set("streakValue", stats.streak);
    set("xpValue", stats.xp);
    set("coinsValue", stats.coins);
    set("heartsValue", stats.hearts);
    set("lessonHearts", stats.hearts);

    const emoji = document.getElementById("courseEmoji");
    const name = document.getElementById("courseName");
    if (emoji) emoji.textContent = user.emoji || "🌎";
    if (name) name.textContent = user.language_name || "Language";
  }

  function toast(message) {
    const region = document.getElementById("toastRegion");
    if (!region) return;
    const node = document.createElement("div");
    node.className = "toast";
    node.textContent = message;
    region.appendChild(node);
    setTimeout(() => node.remove(), 3000);
  }

  function levelFromXP(xp) {
    const level = Math.floor(Math.max(0, xp) / 250) + 1;
    const current = xp % 250;
    return { level, current, next: 250, percent: Math.round(current / 250 * 100) };
  }

  return { renderTop, toast, levelFromXP };
})();
