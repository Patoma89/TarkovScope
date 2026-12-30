/* =====================================================================
   TarkovScope — Economía, Ítems & Progresión TarkovIndex 1:1:
   Achievements (hex badges + 2-col cards), Skills & Mastery (Prestige 1-6),
   Items (4 KPIs + filas con miniatura 80x80 + steppers),
   Secure Containers, Hideout (26 estaciones + detalle nivel),
   Crafting & Seasonal (Kord Breach)
   ===================================================================== */

window.TTCViews = window.TTCViews || {};

/* ================= 1. ACHIEVEMENTS ================= */
window.TTCViews.renderAchievementsView = async function (container) {
  const data = await window.pywebview.api.get_pmc_systems_data();
  const achs = data.achievements || [];
  let q = "", rarity = "All", avail = "All", hideUnlocked = false;

  const rarities = ["All", ...new Set(achs.map(a => a.rarity).filter(Boolean))];
  const cats = ["All", ...new Set(achs.map(a => a.category).filter(Boolean))];

  container.innerHTML = `
    <section class="ti-page-hero">
      <div class="ti-page-hero-left">
        <div class="ti-hero-icon-sq">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2z"/></svg>
        </div>
        <div style="min-width:0;flex:1">
          <div class="ti-eyebrow">PROGRESSION / ACHIEVEMENTS</div>
          <h1 class="ti-page-title">Achievements</h1>
          <p class="ti-page-sub">Los ${achs.length} logros oficiales de Escape from Tarkov con rareza, porcentaje de completado y recompensas.</p>
        </div>
      </div>
      <div class="ti-page-hero-right">
        <div class="ti-kpi-box" style="min-width:175px">
          <div class="ti-kpi-lbl">Unlocked</div>
          <div class="ti-kpi-num green" id="ach-kpi-val">0 / ${achs.length}</div>
        </div>
      </div>
    </section>

    <div class="ti-panel" style="margin-bottom:16px">
      <div style="display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) minmax(0,1fr);gap:12px">
        <div style="display:flex;flex-direction:column;gap:5px">
          <label for="ach-q" style="font-size:12px;color:var(--ti-text-muted)">Search achievements</label>
          <input class="ti-input" id="ach-q" value="" placeholder="Nombre o requisito…" />
        </div>
        <div style="display:flex;flex-direction:column;gap:5px">
          <label for="ach-rar" style="font-size:12px;color:var(--ti-text-muted)">Rarity</label>
          <select class="ti-select" id="ach-rar">${rarities.map(r => `<option value="${escapeHtml(r)}">${r === "All" ? "All rarities" : escapeHtml(r)}</option>`).join("")}</select>
        </div>
        <div style="display:flex;flex-direction:column;gap:5px">
          <label for="ach-cat" style="font-size:12px;color:var(--ti-text-muted)">Category</label>
          <select class="ti-select" id="ach-cat">${cats.map(c => `<option value="${escapeHtml(c)}">${c === "All" ? "All categories" : escapeHtml(c)}</option>`).join("")}</select>
        </div>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
        <label style="display:inline-flex;align-items:center;gap:8px;font-size:12.5px;color:var(--ti-text-soft);cursor:pointer">
          <input type="checkbox" id="ach-hide-done" style="accent-color:var(--ti-gold)" /> Ocultar logros desbloqueados
        </label>
        <span id="ach-count" style="font-size:12px;color:var(--ti-text-dim)">${achs.length} matching · ${achs.length} total achievements</span>
      </div>
    </div>

    <div id="ach-grid-wrap"></div>
  `;

  function drawCards() {
    const unlockedCnt = achs.filter(a => a.unlocked).length;
    const kpiVal = container.querySelector("#ach-kpi-val");
    if (kpiVal) kpiVal.textContent = `${unlockedCnt} / ${achs.length}`;

    const ql = q.trim().toLowerCase();
    const list = achs.filter(a => {
      if (hideUnlocked && a.unlocked) return false;
      if (rarity !== "All" && a.rarity !== rarity) return false;
      if (avail !== "All" && a.category !== avail) return false;
      if (ql && !`${a.name} ${a.condition_es} ${a.condition_en} ${a.category} ${a.rarity} ${a.reward}`.toLowerCase().includes(ql)) return false;
      return true;
    });

    const cntEl = container.querySelector("#ach-count");
    if (cntEl) cntEl.textContent = `${list.length} matching · ${achs.length} total achievements`;

    const wrap = container.querySelector("#ach-grid-wrap");
    wrap.innerHTML = `
      <div class="ti-grid-2">
        ${list.map(a => {
          const cond = window.TTC_LANG === "en" ? (a.condition_en || a.condition_es) : a.condition_es;
          return `
            <div class="ti-subcard ${a.unlocked ? "is-done" : ""}" style="flex-direction:row;align-items:center;gap:14px;padding:12px 14px">
              <div class="ti-thumb-box" style="width:78px;height:78px;padding:3px">${window.TI.achBadgeHtml(a)}</div>
              <div style="flex:1;min-width:0">
                <div style="font-size:11px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--ti-gold)">${escapeHtml(a.rarity || "COMMON")}${a.category ? ` · ${escapeHtml(a.category)}` : ""}</div>
                <div style="font-size:15.5px;font-weight:700;color:var(--ti-text);margin-top:2px;line-height:1.25">${escapeHtml(a.name)}</div>
                <div style="font-size:12px;color:var(--ti-text-muted);line-height:1.45;margin-top:3px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${escapeHtml(cond)}</div>
                <div style="font-size:11.5px;color:var(--ti-text-dim);margin-top:4px">${a.pct_players ?? 0}% completed${a.reward ? ` · ${escapeHtml(a.reward)}` : ""}</div>
              </div>
              <button class="ti-check-btn ${a.unlocked ? "checked" : ""}" data-ach="${escapeHtml(a.id)}" type="button" title="${a.unlocked ? "Unlocked" : "Mark unlocked"}">${window.TI.check}</button>
            </div>
          `;
        }).join("")}
      </div>
    `;

    wrap.querySelectorAll("[data-ach]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const res = await window.pywebview.api.toggle_achievement(btn.dataset.ach);
        const item = achs.find(x => x.id === btn.dataset.ach);
        if (item && res?.ok) {
          item.unlocked = res.unlocked;
          if (res.command_center) window.renderCommandCenter?.(res.command_center);
          drawCards();
        }
      });
    });
  }

  container.querySelector("#ach-q")?.addEventListener("input", (e) => { q = e.target.value; drawCards(); });
  container.querySelector("#ach-rar")?.addEventListener("change", (e) => { rarity = e.target.value; drawCards(); });
  container.querySelector("#ach-cat")?.addEventListener("change", (e) => { avail = e.target.value; drawCards(); });
  container.querySelector("#ach-hide-done")?.addEventListener("change", (e) => { hideUnlocked = e.target.checked; drawCards(); });

  drawCards();
};

/* ================= 2. SKILLS & MASTERY (+ EXPLORE LEVEL 0–51 + PRESTIGE 1–6) ================= */
function _formatSkillEffectLines(rawEffects, level) {
  const lvl = Math.max(0, Math.min(51, Number(level || 0)));
  const effLvl = Math.min(50, lvl);
  const lines = String(rawEffects || "").split(/\r?\n/).filter(l => l.trim());
  if (!lines.length) return [`<div style="font-size:13px;color:var(--ti-text-muted)">—</div>`];
  return lines.map(line => {
    const clean = line.replace(/^[•\-\s]+/, "").trim();
    const scanTarget = clean.replace(/\([^)]*\)/g, " ");
    const matches = Array.from(scanTarget.matchAll(/([+\-])\s*(\d+(?:\.\d+)?)\s*(%|m|s|kg)?/g));
    const badges = [];
    for (const m of matches) {
      const signMul = m[1] === "-" ? -1 : 1;
      const rate = parseFloat(m[2]) * signMul;
      const unit = m[3] || "";
      const val = Math.round(rate * effLvl * 100) / 100;
      const sign = val > 0 ? "+" : "";
      badges.push(`${sign}${val}${unit}`);
    }
    const calcBadge = badges.length
      ? `<span class="ti-badge gold" style="margin-left:auto;white-space:nowrap">${escapeHtml(badges.join(" / "))}</span>`
      : "";
    return `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 10px;border-radius:6px;background:var(--ti-inset);border:1px solid var(--ti-border);font-size:12.5px;color:var(--ti-text-soft)">
        <span>${escapeHtml(clean)}</span>
        ${calcBadge}
      </div>
    `;
  });
}

window.TTCViews.renderSkillsView = async function (container) {
  const data = await window.pywebview.api.get_pmc_systems_data();
  let subtab = "skills"; // skills | prestige
  let skillCat = "All";
  let q = "";
  let selectedSkillId = null;
  let selectedLevel = 0;

  function syncSkillLevelUI(sk) {
    const isElite = selectedLevel >= 51;
    const lvlEl = container.querySelector("#sk-lvl-num");
    if (lvlEl) {
      lvlEl.textContent = `${selectedLevel}${isElite ? " · Elite" : ""}`;
      lvlEl.classList.toggle("green", isElite);
    }
    const headEl = container.querySelector("#sk-eff-heading");
    if (headEl) headEl.textContent = `SKILL EFFECTS (NV. ${selectedLevel})`;
    const listEl = container.querySelector("#sk-eff-list");
    if (listEl) listEl.innerHTML = _formatSkillEffectLines(sk.effects, selectedLevel).join("");
    const eliteEl = container.querySelector("#sk-elite-box");
    if (eliteEl) {
      eliteEl.style.borderColor = isElite ? "var(--ti-gold)" : "var(--ti-border)";
      eliteEl.style.color = isElite ? "var(--ti-gold-bright)" : "var(--ti-green)";
    }
    container.querySelectorAll("[data-sk-preset]").forEach(b => {
      b.classList.toggle("active", Number(b.dataset.skPreset) === selectedLevel);
    });
  }

  function renderSkillDetail(sk) {
    const isEn = window.TTC_LANG === "en";
    const isElite = selectedLevel >= 51;
    const effectRows = _formatSkillEffectLines(sk.effects, selectedLevel).join("");
    const howRows = String(sk.how_to_level || "").split(/\r?\n/).filter(Boolean).map(l => `<li>${escapeHtml(l.replace(/^[•\-\s]+/, ""))}</li>`).join("");

    container.innerHTML = `
      <div style="margin-bottom:14px">
        <button class="ti-return-btn" id="sk-back" type="button">${isEn ? "← All Skills" : "← Todas las Skills"}</button>
      </div>

      <section class="ti-skill-hero">
        <div style="display:flex;align-items:center;gap:14px;flex:1;min-width:min(260px,100%)">
          <div class="ti-thumb-box olive" style="width:64px;height:64px">
            <img src="${escapeHtml(sk.icon_url)}" alt="${escapeHtml(sk.name)}" onerror="this.style.display='none'" />
          </div>
          <div style="min-width:0">
            <div class="ti-eyebrow" style="color:var(--ti-gold)">${escapeHtml(sk.category || "Skill")} / DOCUMENTED</div>
            <h1 class="ti-page-title" style="font-size:24px">${escapeHtml(sk.short_name || sk.name)}</h1>
            <p class="ti-page-sub" style="margin-top:4px">${escapeHtml(sk.name)}${sk.requirements ? ` · ${escapeHtml(sk.requirements)}` : ""}</p>
          </div>
        </div>
        <div class="ti-skill-lvl-box">
          <div class="ti-kpi-lbl">${isEn ? "Selected level" : "Nivel"}</div>
          <div class="ti-kpi-num ${isElite ? "green" : ""}" id="sk-lvl-num" style="font-size:24px">${selectedLevel}${isElite ? " · Elite" : ""}</div>
        </div>
      </section>

      <div class="ti-skill-slider-box">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <strong style="font-size:13.5px;color:var(--ti-text)">Explore level 0–51</strong>
          <span style="font-size:12px;color:var(--ti-text-dim)">0 Starting · 25 Experienced · 51 Elite</span>
        </div>
        <input class="ti-skill-range" id="sk-lvl-slider" type="range" min="0" max="51" step="1" value="${selectedLevel}" />
        <div class="ti-skill-presets">
          ${[0, 10, 20, 30, 40, 50, 51].map(lv => `
            <button class="ti-pill ${selectedLevel === lv ? "active" : ""}" data-sk-preset="${lv}" type="button">${lv === 51 ? "Elite" : lv}</button>
          `).join("")}
        </div>
      </div>

      <div class="ti-grid-2">
        <div class="ti-panel">
          <div class="ti-eyebrow" id="sk-eff-heading" style="margin:0">SKILL EFFECTS (NV. ${selectedLevel})</div>
          <div id="sk-eff-list" style="display:flex;flex-direction:column;gap:6px">${effectRows}</div>
          <div id="sk-elite-box" style="padding:12px;border-radius:8px;background:var(--ti-inset);border:1px solid ${isElite ? "var(--ti-gold)" : "var(--ti-border)"};font-size:12.5px;color:${isElite ? "var(--ti-gold-bright)" : "var(--ti-green)"};white-space:pre-line;line-height:1.5">
            <strong>Elite Nv.51:</strong>\n${escapeHtml(sk.elite_perk || "—")}
          </div>
        </div>
        <div class="ti-panel">
          <div class="ti-eyebrow" style="color:var(--ti-blue);margin:0">HOW TO LEVEL</div>
          <ul style="margin:0 0 0 18px;font-size:13px;color:var(--ti-text-soft);line-height:1.65">${howRows || "<li>Subí jugando raids de forma natural.</li>"}</ul>
          ${sk.note ? `<div style="font-size:12px;color:var(--ti-text-dim)">${escapeHtml(sk.note)}</div>` : ""}
        </div>
      </div>
    `;

    container.querySelector("#sk-back")?.addEventListener("click", () => { selectedSkillId = null; render(); });
    const slider = container.querySelector("#sk-lvl-slider");
    const onSlide = (e) => {
      selectedLevel = Math.max(0, Math.min(51, Number(e.target.value || 0)));
      syncSkillLevelUI(sk);
    };
    slider?.addEventListener("input", onSlide);
    slider?.addEventListener("change", onSlide);
    container.querySelectorAll("[data-sk-preset]").forEach(b => b.addEventListener("click", () => {
      selectedLevel = Number(b.dataset.skPreset || 0);
      if (slider) slider.value = String(selectedLevel);
      syncSkillLevelUI(sk);
    }));
  }

  function render() {
    if (selectedSkillId) {
      const sk = (data.skills || []).find(s => s.id === selectedSkillId);
      if (sk) { renderSkillDetail(sk); return; }
      selectedSkillId = null;
    }
    const isEn = window.TTC_LANG === "en";
    const cats = ["All", ...new Set((data.skills || []).map(s => s.category).filter(Boolean))];
    const rm = data.prestige_reset_matrix || {};

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">PROGRESSION / SKILLS &amp; PRESTIGE</div>
            <h1 class="ti-page-title">Skills &amp; Mastery</h1>
            <p class="ti-page-sub">${isEn ? `${(data.skills || []).length} skills with interactive 0–51 level calculator, Elite perks and Prestige P1–P6.` : `${(data.skills || []).length} skills con calculadora interactiva 0–51, Perks Élite y sistema Prestige P1–P6.`}</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs">
            <button class="ti-seg-btn ${subtab === "skills" ? "active" : ""}" data-sk-st="skills" type="button">Character skills</button>
            <button class="ti-seg-btn ${subtab === "prestige" ? "active" : ""}" data-sk-st="prestige" type="button">Prestige (P${data.prestige_level})</button>
          </div>
        </div>
      </section>

      ${subtab === "skills" ? `
        <div class="ti-grid-3" style="margin-bottom:16px">
          <div class="ti-kpi-box"><div class="ti-kpi-lbl">Character skills</div><div class="ti-kpi-num">${(data.skills || []).length}</div></div>
          <div class="ti-kpi-box"><div class="ti-kpi-lbl">Elite level</div><div class="ti-kpi-num green">51</div></div>
          <div class="ti-kpi-box"><div class="ti-kpi-lbl">Prestige level</div><div class="ti-kpi-num blue">P${data.prestige_level}</div></div>
        </div>

        <div class="ti-panel" style="margin-bottom:16px">
          <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
            <input class="ti-input" id="sk-q" value="${escapeHtml(q)}" placeholder="${isEn ? "Search skill, Elite perk or how to level…" : "Buscar skill, perk élite o método de leveo…"}" style="flex:1;min-width:220px" />
            <div class="ti-pill-row">
              ${cats.map(c => `<button class="ti-pill ${skillCat === c ? "active" : ""}" data-scat="${escapeHtml(c)}" type="button">${escapeHtml(c)}</button>`).join("")}
            </div>
          </div>
        </div>
        <div id="sk-grid-wrap"></div>
      ` : `
        <div class="ti-panel" style="margin-bottom:16px;flex-direction:row;align-items:center;justify-content:space-between;flex-wrap:wrap">
          <strong style="font-size:15px">Tu Nivel de Prestige Activo: <span style="color:var(--ti-gold)">P${data.prestige_level}</span></strong>
          <div class="ti-pill-row">
            ${[0, 1, 2, 3, 4, 5, 6].map(lv => `<button class="ti-pill ${data.prestige_level === lv ? "active" : ""}" data-plv="${lv}" type="button">P${lv}</button>`).join("")}
          </div>
        </div>
        <div class="ti-grid-2" style="margin-bottom:16px">
          ${(data.prestige_levels || []).map(p => `
            <div class="ti-subcard">
              <div style="display:flex;align-items:center;gap:12px">
                <div class="ti-thumb-box olive" style="width:54px;height:54px"><img src="${escapeHtml(p.icon_url)}" alt="${escapeHtml(p.name || "Provisión")}" loading="lazy" decoding="async" onerror="this.style.display='none'" /></div>
                <div>
                  <strong style="color:var(--ti-gold);font-size:15px">${escapeHtml(p.title_es)}</strong>
                  <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(p.summary_es)}</div>
                </div>
              </div>
              <ul style="margin:0 0 0 18px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.5">${(p.requirements_es || []).map(r => `<li>${escapeHtml(r)}</li>`).join("")}</ul>
              <div style="font-size:12px;color:var(--ti-green)"><strong>Recompensas:</strong> ${(p.rewards_es || []).join(" · ")}</div>
            </div>
          `).join("")}
        </div>
        <div class="ti-grid-2">
          <div class="ti-panel"><div class="ti-eyebrow" style="color:var(--ti-green);margin:0">SE CONSERVA</div><ul style="margin:0 0 0 18px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.6">${(rm.kept || []).map(x => `<li>${escapeHtml(typeof x === "string" ? x : (x.es || x.title_es || ""))}</li>`).join("")}</ul></div>
          <div class="ti-panel"><div class="ti-eyebrow" style="color:var(--ti-red);margin:0">SE REINICIA</div><ul style="margin:0 0 0 18px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.6">${(rm.reset || []).map(x => `<li>${escapeHtml(typeof x === "string" ? x : (x.es || x.title_es || ""))}</li>`).join("")}</ul></div>
        </div>
      `}
    `;

    container.querySelectorAll("[data-sk-st]").forEach(b => b.addEventListener("click", () => { subtab = b.dataset.skSt; render(); }));

    if (subtab === "skills") {
      const drawSkills = () => {
        const ql = q.trim().toLowerCase();
        const list = (data.skills || []).filter(s =>
          (skillCat === "All" || s.category === skillCat)
          && (!ql || `${s.name} ${s.category} ${s.effects || ""} ${s.elite_perk || ""}`.toLowerCase().includes(ql))
        );
        container.querySelector("#sk-grid-wrap").innerHTML = `
          <div class="ti-grid-2">
            ${list.map(s => `
              <button class="ti-subcard clickable" data-open-skill="${escapeHtml(s.id)}" type="button">
                <div style="display:flex;align-items:center;gap:12px;width:100%">
                  <div class="ti-thumb-box olive" style="width:56px;height:56px"><img src="${escapeHtml(s.icon_url)}" alt="${escapeHtml(s.name || "Estimulante")}" loading="lazy" decoding="async" onerror="this.style.display='none'" /></div>
                  <div style="min-width:0;flex:1">
                    <div class="ti-eyebrow" style="margin:0">${escapeHtml(s.category)}</div>
                    <strong style="font-size:16px;color:var(--ti-text)">${escapeHtml(s.name)}</strong>
                  </div>
                  <span class="ti-badge gold">0–51 ›</span>
                </div>
                <div style="font-size:12.5px;color:var(--ti-text-soft);white-space:pre-line">${escapeHtml(s.effects || "")}</div>
                <div style="padding:8px 10px;border-radius:6px;background:var(--ti-card);border:1px solid var(--ti-border);font-size:12px;color:var(--ti-green);white-space:pre-line;width:100%"><strong>Elite Nv.51:</strong> ${escapeHtml(s.elite_perk || "")}</div>
              </button>
            `).join("")}
          </div>
        `;
        container.querySelectorAll("[data-open-skill]").forEach(b => b.addEventListener("click", () => {
          selectedSkillId = b.dataset.openSkill;
          selectedLevel = 0;
          render();
        }));
      };
      container.querySelector("#sk-q")?.addEventListener("input", (e) => { q = e.target.value; drawSkills(); });
      container.querySelectorAll("[data-scat]").forEach(b => b.addEventListener("click", () => {
        skillCat = b.dataset.scat;
        container.querySelectorAll("[data-scat]").forEach(x => x.classList.toggle("active", x.dataset.scat === skillCat));
        drawSkills();
      }));
      drawSkills();
    } else {
      container.querySelectorAll("[data-plv]").forEach(btn => btn.addEventListener("click", async () => {
        const res = await window.pywebview.api.set_prestige_lvl(Number(btn.dataset.plv));
        if (res?.ok) {
          data.prestige_level = res.prestige_level;
          if (res.command_center) window.renderCommandCenter?.(res.command_center);
          render();
          showToast(`✓ Prestige P${res.prestige_level}`);
        }
      }));
    }
  }

  render();
};

/* ================= 3. ITEMS (4 KPIs + FILAS CON MINIATURA Y STEPPER) ================= */
window.TTCViews.renderItemsView = async function (container, initialSubtab = "fir") {
  const data = await window.pywebview.api.get_hideout_and_flea_data();
  let subtab = initialSubtab === "kappa" ? "kappa" : "fir"; // fir | kappa | keys | meds | barters
  let keysCache = null;
  let medsCache = null;
  let q = "";
  let filter = "all"; // all | pending | done
  let limit = 40;

  async function ensureExtra(st) {
    if (st === "keys" && !keysCache) keysCache = await window.pywebview.api.get_keys_data();
    if (st === "meds" && !medsCache) medsCache = await window.pywebview.api.get_medical_and_provisions_data();
  }

  async function render() {
    await ensureExtra(subtab);
    const fir = data.fir_items || [];
    const kappa = data.kappa_items || [];
    const barters = data.barters || [];
    const firReqTotal = fir.length;
    const firDoneCnt = fir.filter(x => x.collected >= x.total_required).length;
    const firShortCnt = firReqTotal - firDoneCnt;
    const firCollectedSum = fir.reduce((acc, x) => acc + Math.min(x.collected, x.total_required), 0);
    const kappaDone = kappa.filter(x => x.collected).length;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="M3.27 6.96L12 12.01l8.73-5.05M12 22.08V12"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ITEMS &amp; COMBAT / ITEMS</div>
            <h1 class="ti-page-title">Items</h1>
            <p class="ti-page-sub">Ítems Found in Raid para misiones, Kappa Collector, llaves, medicina y trueques con miniaturas reales.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs" style="flex-wrap:wrap">
            <button class="ti-seg-btn ${subtab === "fir" ? "active" : ""}" data-it-st="fir" type="button">Items FiR (${firReqTotal})</button>
            <button class="ti-seg-btn ${subtab === "kappa" ? "active" : ""}" data-it-st="kappa" type="button">Kappa (${kappa.length})</button>
            <button class="ti-seg-btn ${subtab === "keys" ? "active" : ""}" data-it-st="keys" type="button">Keys</button>
            <button class="ti-seg-btn ${subtab === "meds" ? "active" : ""}" data-it-st="meds" type="button">Medical &amp; Food</button>
            <button class="ti-seg-btn ${subtab === "barters" ? "active" : ""}" data-it-st="barters" type="button">Barters (${barters.length})</button>
          </div>
        </div>
      </section>

      <div class="ti-grid-4" style="margin-bottom:16px">
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Required items</div><div class="ti-kpi-num">${firReqTotal}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Short</div><div class="ti-kpi-num" style="color:var(--ti-red)">${firShortCnt}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Units logged</div><div class="ti-kpi-num green">${firCollectedSum}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Collector</div><div class="ti-kpi-num blue">${kappaDone} / ${kappa.length}</div></div>
      </div>

      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="it-q" value="${escapeHtml(q)}" placeholder="Buscar ítem o quest asociada…" style="flex:1;min-width:220px" />
          <div class="ti-pill-row">
            <button class="ti-pill ${filter === "all" ? "active" : ""}" data-it-f="all" type="button">Todos</button>
            <button class="ti-pill ${filter === "pending" ? "active" : ""}" data-it-f="pending" type="button">Pendientes</button>
            <button class="ti-pill ${filter === "done" ? "active" : ""}" data-it-f="done" type="button">Completos</button>
          </div>
          <span id="it-count" style="font-size:12px;color:var(--ti-text-dim)"></span>
        </div>
      </div>

      <div id="it-rows-wrap" style="display:flex;flex-direction:column;gap:8px"></div>
    `;

    function drawRows() {
      const ql = q.trim().toLowerCase();
      const wrap = container.querySelector("#it-rows-wrap");
      const cntEl = container.querySelector("#it-count");

      if (subtab === "kappa") {
        const list = kappa.filter(it => {
          if (filter === "pending" && it.collected) return false;
          if (filter === "done" && !it.collected) return false;
          if (ql && !`${it.name} ${it.boss_or_spot}`.toLowerCase().includes(ql)) return false;
          return true;
        });
        if (cntEl) cntEl.textContent = `${list.length} ítems`;
        wrap.innerHTML = list.map(it => `
          <div class="ti-item-row ${it.collected ? "is-done" : ""}">
            <div style="display:flex;align-items:center;gap:14px;min-width:0">
              <div class="ti-thumb-box" style="width:76px;height:76px"><img src="${escapeHtml(it.icon_url)}" alt="${escapeHtml(it.name || "Ítem Kappa")}" loading="lazy" decoding="async" /></div>
              <div style="min-width:0">
                <strong style="font-size:15px;color:var(--ti-text)">${escapeHtml(it.name)}</strong>
                <div style="font-size:12.5px;color:var(--ti-text-dim);margin-top:2px">${escapeHtml(it.boss_or_spot || "Collector FiR")}</div>
              </div>
            </div>
            <div><span class="ti-badge ${it.collected ? "green" : "gold"}">${it.collected ? "En alijo" : "Falta 1"}</span></div>
            <div style="display:flex;justify-content:flex-end">
              <button class="${it.collected ? "ti-btn-gold" : "ti-btn-dark"}" data-it-kap="${escapeHtml(it.name)}" type="button">${it.collected ? "✓ En alijo" : "+1 Alijo"}</button>
            </div>
          </div>
        `).join("");
        wrap.querySelectorAll("[data-it-kap]").forEach(btn => btn.addEventListener("click", async () => {
          const res = await window.pywebview.api.toggle_kappa_item(btn.dataset.itKap);
          if (res?.ok) {
            const it = kappa.find(x => x.name === btn.dataset.itKap);
            if (it) it.collected = res.collected;
            if (res.command_center) window.renderCommandCenter?.(res.command_center);
            render();
          }
        }));
        return;
      }

      if (subtab === "keys") {
        const list = (keysCache?.items || []).filter(k => !ql || `${k.name} ${k.map} ${k.opens} ${k.loot}`.toLowerCase().includes(ql));
        if (cntEl) cntEl.textContent = `${list.length} llaves`;
        wrap.innerHTML = list.slice(0, limit).map(k => `
          <div class="ti-item-row">
            <div style="display:flex;align-items:center;gap:14px;min-width:0">
              <div class="ti-thumb-box" style="width:68px;height:68px"><img src="${escapeHtml(k.icon_url)}" alt="${escapeHtml(k.name || "Llave")}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='/cache/items/_default_item.webp'" /></div>
              <div style="min-width:0">
                <strong style="font-size:14.5px;color:var(--ti-text)">${escapeHtml(k.name)}</strong>
                <div style="font-size:12px;color:var(--ti-text-dim);margin-top:2px">${escapeHtml(k.map)} · ${escapeHtml(k.opens || k.loot || "")}</div>
              </div>
            </div>
            <div><span class="ti-badge gold">${escapeHtml(k.tier || k.category || "Key")}</span></div>
            <div style="text-align:right;font-size:12px;color:var(--ti-text-muted)">${escapeHtml(k.category || "Llave")}</div>
          </div>
        `).join("") + (list.length > limit ? `<div style="margin-top:10px;text-align:center"><button class="ti-btn-dark" id="it-more" type="button">Mostrar más (${list.length - limit} restantes)</button></div>` : "");
        wrap.querySelector("#it-more")?.addEventListener("click", () => { limit += 40; drawRows(); });
        return;
      }

      if (subtab === "meds") {
        const merged = [...(medsCache?.medical || []), ...(medsCache?.provisions || [])];
        const list = merged.filter(m => !ql || `${m.name} ${m.category} ${m.cures || ""} ${m.effects || ""}`.toLowerCase().includes(ql));
        if (cntEl) cntEl.textContent = `${list.length} ítems`;
        wrap.innerHTML = list.slice(0, limit).map(m => `
          <div class="ti-item-row">
            <div style="display:flex;align-items:center;gap:14px;min-width:0">
              <div class="ti-thumb-box" style="width:68px;height:68px"><img src="${escapeHtml(m.icon_url)}" alt="${escapeHtml(m.name || "Módulo")}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='/cache/items/_default_item.webp'" /></div>
              <div style="min-width:0">
                <strong style="font-size:14.5px;color:var(--ti-text)">${escapeHtml(m.name)}</strong>
                <div style="font-size:12px;color:var(--ti-text-dim);margin-top:2px">${escapeHtml(m.cures || m.effects || m.description || "")}</div>
              </div>
            </div>
            <div><span class="ti-badge blue">${escapeHtml(m.category || "Med")}</span></div>
            <div style="text-align:right;font-size:12px;color:var(--ti-gold);font-family:var(--font-mono)">${m.uses ? `${m.uses} usos` : (m.energy_delta ? `E ${m.energy_delta} / H ${m.hydration_delta || 0}` : "")}</div>
          </div>
        `).join("");
        return;
      }

      if (subtab === "barters") {
        const list = barters.filter(b => !ql || `${b.reward_name} ${b.trader} ${b.required_summary || ""}`.toLowerCase().includes(ql));
        if (cntEl) cntEl.textContent = `${list.length} barters`;
        wrap.innerHTML = list.slice(0, limit).map(b => `
          <div class="ti-item-row">
            <div style="display:flex;align-items:center;gap:14px;min-width:0">
              <div class="ti-thumb-box" style="width:68px;height:68px"><img src="${escapeHtml(b.icon_url)}" alt="${escapeHtml(b.name || b.reward || "Trueque")}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='/cache/items/_default_item.webp'" /></div>
              <div style="min-width:0">
                <strong style="font-size:14.5px;color:var(--ti-text)">${escapeHtml(b.reward_name || b.name || "")}</strong>
                <div style="font-size:12px;color:var(--ti-text-dim);margin-top:2px">${escapeHtml(b.required_summary || (b.required_items || []).map(r => `${r.count}x ${r.name}`).join(" + "))}</div>
              </div>
            </div>
            <div><span class="ti-badge gold">${escapeHtml(b.trader || "Trader")} LL${b.loyalty_level || 1}</span></div>
            <div style="text-align:right;font-size:12px;color:var(--ti-green);font-family:var(--font-mono)">${b.value_rub ? `${Number(b.value_rub).toLocaleString("es-AR")} ₽` : "Barter"}</div>
          </div>
        `).join("") + (list.length > limit ? `<div style="margin-top:10px;text-align:center"><button class="ti-btn-dark" id="it-more" type="button">Mostrar más (${list.length - limit} restantes)</button></div>` : "");
        wrap.querySelector("#it-more")?.addEventListener("click", () => { limit += 40; drawRows(); });
        return;
      }

      const list = fir.filter(x => {
        const done = x.collected >= x.total_required;
        if (filter === "pending" && done) return false;
        if (filter === "done" && !done) return false;
        if (ql && !`${x.item_name} ${(x.quests || []).join(" ")}`.toLowerCase().includes(ql)) return false;
        return true;
      });
      if (cntEl) cntEl.textContent = `${list.length} ítems`;

      const shown = list.slice(0, limit);
      wrap.innerHTML = shown.map(x => {
        const done = x.collected >= x.total_required;
        const missing = Math.max(0, x.total_required - x.collected);
        return `
          <div class="ti-item-row ${done ? "is-done" : ""}">
            <div style="display:flex;align-items:center;gap:14px;min-width:0">
              <div class="ti-thumb-box" style="width:76px;height:76px">
                ${x.icon_url ? `<img src="${escapeHtml(x.icon_url)}" alt="${escapeHtml(x.name || "Ítem")}" loading="lazy" decoding="async" onerror="this.style.display='none'" />` : window.TI.ammoBoxSvg}
              </div>
              <div style="min-width:0;flex:1">
                <strong style="font-size:15px;color:var(--ti-text)">${escapeHtml(x.item_name)}</strong>
                <div style="font-size:12px;color:var(--ti-text-dim);margin-top:3px">${escapeHtml((x.quests || []).slice(0, 2).join(" · "))}${(x.quests || []).length > 2 ? ` (+${x.quests.length - 2})` : ""}</div>
              </div>
            </div>
            <div><span class="ti-badge ${done ? "green" : "gold"}">${done ? "Completo" : `${missing} short`}</span></div>
            <div style="display:flex;align-items:center;justify-content:flex-end;gap:6px">
              <button class="ti-btn-dark" data-fir-dec="${escapeHtml(x.item_name)}" type="button" style="width:32px;height:32px;padding:0;justify-content:center">−</button>
              <span style="font-family:var(--font-mono);font-size:13px;font-weight:800;min-width:48px;text-align:center;color:${done ? "var(--ti-green)" : "var(--ti-gold)"}">${x.collected}/${x.total_required}</span>
              <button class="ti-btn-dark" data-fir-inc="${escapeHtml(x.item_name)}" type="button" style="width:32px;height:32px;padding:0;justify-content:center">+</button>
            </div>
          </div>
        `;
      }).join("") + (list.length > limit ? `<div style="margin-top:10px;text-align:center"><button class="ti-btn-dark" id="it-more" type="button">Mostrar más (${list.length - limit} restantes)</button></div>` : "");

      const setFir = async (name, target) => {
        const it = fir.find(i => i.item_name === name);
        if (!it) return;
        const r = await window.pywebview.api.set_fir_stash_count(name, Math.max(0, target));
        if (r?.ok) { it.collected = r.count; render(); }
      };
      wrap.querySelectorAll("[data-fir-inc]").forEach(b => b.addEventListener("click", () => {
        const it = fir.find(i => i.item_name === b.dataset.firInc); if (it) setFir(it.item_name, it.collected + 1);
      }));
      wrap.querySelectorAll("[data-fir-dec]").forEach(b => b.addEventListener("click", () => {
        const it = fir.find(i => i.item_name === b.dataset.firDec); if (it) setFir(it.item_name, it.collected - 1);
      }));
      wrap.querySelector("#it-more")?.addEventListener("click", () => { limit += 40; drawRows(); });
    }

    container.querySelectorAll("[data-it-st]").forEach(b => b.addEventListener("click", () => { subtab = b.dataset.itSt; limit = 40; render(); }));
    container.querySelectorAll("[data-it-f]").forEach(b => b.addEventListener("click", () => {
      filter = b.dataset.itF; limit = 40;
      container.querySelectorAll("[data-it-f]").forEach(x => x.classList.toggle("active", x.dataset.itF === filter));
      drawRows();
    }));
    container.querySelector("#it-q")?.addEventListener("input", (e) => { q = e.target.value; limit = 40; drawRows(); });

    drawRows();
  }

  render();
};

/* ================= 4. SECURE CONTAINERS ================= */
window.TTCViews.renderContainersView = async function (container) {
  const data = await window.pywebview.api.get_containers_data();
  let q = "", cat = "Todos", selId = null;
  const cats = ["Todos", ...new Set((data.items || []).map(i => i.category).filter(Boolean))];

  function renderDetail(cur) {
    container.innerHTML = `
      <div style="margin-bottom:14px"><button class="ti-return-btn" id="ct-back" type="button">← Todos los contenedores</button></div>
      <section class="ti-page-hero">
        <div class="ti-page-hero-left" style="align-items:center">
          <div class="ti-thumb-box olive" style="width:90px;height:90px"><img src="${escapeHtml(cur.icon_url)}" alt="${escapeHtml(cur.name || "Contenedor")}" decoding="async" onerror="this.style.display='none'" /></div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ITEMS &amp; COMBAT / ${escapeHtml(cur.category || "")}</div>
            <h1 class="ti-page-title">${escapeHtml(cur.name)}</h1>
            <p class="ti-page-sub">${cur.slots} slots internos · Eficiencia ${cur.efficiency}x · ${escapeHtml(cur.external_grid || "")}</p>
          </div>
        </div>
      </section>
      <div class="ti-grid-4" style="margin-bottom:16px">
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Capacity</div><div class="ti-kpi-num">${cur.slots} slots</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">External grid</div><div class="ti-kpi-num blue">${escapeHtml(cur.external_grid || "—")}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Efficiency</div><div class="ti-kpi-num green">${cur.efficiency}x</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Weight</div><div class="ti-kpi-num">${cur.weight_kg ?? "—"} kg</div></div>
      </div>
      <div class="ti-panel"><div class="ti-eyebrow" style="margin:0">QUÉ PUEDE GUARDAR / OBTENCIÓN</div><div style="font-size:13.5px;color:var(--ti-text-soft)">${escapeHtml(cur.holds || cur.layout || "—")}</div></div>
    `;
    container.querySelector("#ct-back")?.addEventListener("click", () => { selId = null; renderDirectory(); });
  }

  function renderDirectory() {
    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">${window.TI.shield}</div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ITEMS &amp; COMBAT / SECURE CONTAINERS</div>
            <h1 class="ti-page-title">Secure Containers</h1>
            <p class="ti-page-sub">Contenedores seguros, cajas de almacenamiento, rigs, mochilas y comparativa SICC vs Docs.</p>
          </div>
        </div>
      </section>
      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="ct-q" value="${escapeHtml(q)}" placeholder="Buscar Kappa, SICC, Docs, caja o mochila…" style="flex:1;min-width:220px" />
          <div class="ti-pill-row">${cats.map(c => `<button class="ti-pill ${cat === c ? "active" : ""}" data-ctcat="${escapeHtml(c)}" type="button">${escapeHtml(c)}</button>`).join("")}</div>
        </div>
      </div>
      <div class="ti-grid-3" id="ct-grid"></div>
    `;
    const drawGrid = () => {
      const ql = q.trim().toLowerCase();
      const list = (data.items || []).filter(i => (cat === "Todos" || i.category === cat) && (!ql || `${i.name} ${i.holds || ""}`.toLowerCase().includes(ql)));
      const g = container.querySelector("#ct-grid");
      g.innerHTML = list.map(it => `
        <button class="ti-card-surface clickable" data-ctid="${escapeHtml(it.id)}" type="button" style="padding:18px;gap:12px">
          <div style="display:flex;align-items:center;gap:12px">
            <div class="ti-thumb-box" style="width:76px;height:76px"><img src="${escapeHtml(it.icon_url)}" alt="${escapeHtml(it.name || "Ítem")}" loading="lazy" decoding="async" onerror="this.style.visibility='hidden'" /></div>
            <div style="flex:1;min-width:0">
              <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(it.category || "")}</div>
              <div style="font-size:15.5px;font-weight:700;color:var(--ti-text)">${escapeHtml(it.name)}</div>
            </div>
            <span class="ti-badge gold">${it.slots}</span>
          </div>
          <div style="display:flex;justify-content:space-between;padding-top:10px;border-top:1px solid var(--ti-divider);font-size:12px;color:var(--ti-text-dim)">
            <span>Grid: ${escapeHtml(it.external_grid || "—")} · ${it.efficiency}x</span>
            <span>${it.weight_kg ?? "—"} kg</span>
          </div>
        </button>
      `).join("");
      g.querySelectorAll("[data-ctid]").forEach(b => b.addEventListener("click", () => { selId = b.dataset.ctid; renderDetail(data.items.find(x => x.id === selId)); }));
    };
    container.querySelector("#ct-q")?.addEventListener("input", (e) => { q = e.target.value; drawGrid(); });
    container.querySelectorAll("[data-ctcat]").forEach(b => b.addEventListener("click", () => {
      cat = b.dataset.ctcat;
      container.querySelectorAll("[data-ctcat]").forEach(x => x.classList.toggle("active", x.dataset.ctcat === cat));
      drawGrid();
    }));
    drawGrid();
  }

  renderDirectory();
};

/* ================= 5. HIDEOUT (26 ESTACIONES + DETALLE POR NIVEL) ================= */
window.TTCViews.renderHideoutView = async function (container) {
  let data = await window.pywebview.api.get_hideout_and_flea_data();
  let search = "";
  let filter = "all"; // all | pending | maxed
  let selectedStation = null;
  let activeStageLv = 1;

  function groupStations() {
    const map = new Map();
    for (const m of (data.hideout || [])) {
      const arr = map.get(m.station) || [];
      arr.push(m);
      map.set(m.station, arr);
    }
    return Array.from(map.entries()).map(([station, stages]) => {
      stages.sort((a, b) => a.level - b.level);
      const maxLv = stages[stages.length - 1]?.max_level || stages.length;
      const doneLv = stages.filter(s => s.is_completed).reduce((mx, s) => Math.max(mx, s.level), 0);
      return { station, stages, maxLv, doneLv, icon_url: stages[0]?.icon_url || "" };
    });
  }

  function renderStationDetail(st) {
    const stage = st.stages.find(s => s.level === activeStageLv) || st.stages[0];
    container.innerHTML = `
      <div style="margin-bottom:14px"><button class="ti-return-btn" id="hd-back" type="button">← Todos los módulos</button></div>

      <section class="ti-page-hero">
        <div class="ti-page-hero-left" style="align-items:center">
          <div class="ti-hero-icon-sq">${window.TI.hideoutIcons.default}</div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">HIDEOUT / STATION</div>
            <h1 class="ti-page-title">${escapeHtml(st.station)}</h1>
            <p class="ti-page-sub">Nivel actual ${st.doneLv} / ${st.maxLv}</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs">
            ${st.stages.map(s => `<button class="ti-seg-btn ${s.level === stage.level ? "active" : ""}" data-hd-lv="${s.level}" type="button">Level ${s.level}${s.is_completed ? " ✓" : ""}</button>`).join("")}
          </div>
        </div>
      </section>

      <div class="ti-panel" style="gap:16px">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
          <div>
            <strong style="font-size:18px;color:var(--ti-text)">${escapeHtml(st.station)} · Level ${stage.level}</strong>
            <div style="font-size:12.5px;color:var(--ti-text-muted);margin-top:2px">Tiempo: ${escapeHtml(stage.construction_time || "Instant")}</div>
          </div>
          <button class="${stage.is_completed ? "ti-btn-gold" : "ti-btn-dark"}" id="hd-toggle-stage" type="button">
            ${stage.is_completed ? "✓ Nivel construido" : `Marcar Level ${stage.level} construido`}
          </button>
        </div>

        <div class="ti-grid-2">
          <div class="ti-subcard">
            <div class="ti-eyebrow" style="margin:0">MATERIALS &amp; REQUIREMENTS</div>
            <ul style="margin:0 0 0 18px;font-size:13px;color:var(--ti-text-soft);line-height:1.65">
              ${(stage.requirements_lines || []).map(r => `<li>${escapeHtml(r)}</li>`).join("") || "<li>Sin requisitos adicionales.</li>"}
            </ul>
          </div>
          <div class="ti-subcard">
            <div class="ti-eyebrow" style="color:var(--ti-blue);margin:0">BONUSES &amp; FUNCTIONS</div>
            <ul style="margin:0 0 0 18px;font-size:13px;color:var(--ti-text-soft);line-height:1.65">
              ${(stage.function_lines || []).map(f => `<li>${escapeHtml(f)}</li>`).join("") || "<li>Mejora de estación del refugio.</li>"}
            </ul>
          </div>
        </div>
      </div>
    `;

    container.querySelector("#hd-back")?.addEventListener("click", () => { selectedStation = null; renderDirectory(); });
    container.querySelectorAll("[data-hd-lv]").forEach(b => b.addEventListener("click", () => { activeStageLv = Number(b.dataset.hdLv); renderStationDetail(st); }));
    container.querySelector("#hd-toggle-stage")?.addEventListener("click", async () => {
      const res = await window.pywebview.api.toggle_hideout_module(stage.key);
      if (res?.ok) {
        data = await window.pywebview.api.get_hideout_and_flea_data();
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        const updated = groupStations().find(x => x.station === st.station);
        if (updated) renderStationDetail(updated);
      }
    });
  }

  function renderDirectory() {
    const stations = groupStations();
    if (selectedStation) {
      const found = stations.find(s => s.station === selectedStation);
      if (found) { renderStationDetail(found); return; }
      selectedStation = null;
    }

    const totalMods = stations.length;
    const totalStages = (data.hideout || []).length;
    const builtStages = (data.hideout || []).filter(m => m.is_completed).length;
    const maxedMods = stations.filter(s => s.doneLv >= s.maxLv).length;
    const builtMods = stations.filter(s => s.doneLv > 0).length;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">${window.TI.hideoutIcons.default}</div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ECONOMY / HIDEOUT</div>
            <h1 class="ti-page-title">Hideout</h1>
            <p class="ti-page-sub">Estaciones del Refugio, progreso por nivel, requisitos de construcción y beneficios.</p>
          </div>
        </div>
      </section>

      <div class="ti-grid-4" style="margin-bottom:16px">
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Modules built</div><div class="ti-kpi-num">${builtMods} / ${totalMods}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Upgrade stages</div><div class="ti-kpi-num green">${builtStages} / ${totalStages}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Fully upgraded</div><div class="ti-kpi-num blue">${maxedMods}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Remaining stages</div><div class="ti-kpi-num">${totalStages - builtStages}</div></div>
      </div>

      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="hd-q" value="${escapeHtml(search)}" placeholder="Buscar módulo o requisito…" style="flex:1;min-width:220px" />
          <div class="ti-pill-row">
            <button class="ti-pill ${filter === "all" ? "active" : ""}" data-hdf="all" type="button">All modules (${totalMods})</button>
            <button class="ti-pill ${filter === "pending" ? "active" : ""}" data-hdf="pending" type="button">Not maxed</button>
            <button class="ti-pill ${filter === "maxed" ? "active" : ""}" data-hdf="maxed" type="button">Fully upgraded</button>
          </div>
        </div>
      </div>

      <div class="ti-grid-3" id="hd-grid"></div>
    `;

    const drawStations = () => {
      const ql = search.trim().toLowerCase();
      const visible = stations.filter(st => {
        if (filter === "pending" && st.doneLv >= st.maxLv) return false;
        if (filter === "maxed" && st.doneLv < st.maxLv) return false;
        if (ql && !`${st.station} ${st.stages.map(s => (s.requirements_lines || []).join(" ")).join(" ")}`.toLowerCase().includes(ql)) return false;
        return true;
      });
      const g = container.querySelector("#hd-grid");
      g.innerHTML = visible.map(st => {
        const nextLv = Math.min(st.maxLv, st.doneLv + 1);
        return `
          <button class="ti-card-surface clickable ti-centered-card ${st.doneLv >= st.maxLv ? "is-done" : ""}" data-open-st="${escapeHtml(st.station)}" type="button">
            <span class="ti-card-corner-arrow">${window.TI.chevron}</span>
            <div class="ti-thumb-box olive" style="width:86px;height:86px;padding:8px;margin:2px auto 0">
              ${st.icon_url ? `<img src="${escapeHtml(st.icon_url)}" alt="${escapeHtml(st.station)}" loading="lazy" onerror="this.style.display='none'" />` : window.TI.hideoutIcons.default}
            </div>
            <div>
              <h2 style="font-size:17px;font-weight:700;color:var(--ti-text);margin:0">${escapeHtml(st.station)}</h2>
              <div style="font-size:12.5px;color:var(--ti-text-muted);margin-top:3px">Level ${st.doneLv} / ${st.maxLv}</div>
            </div>
            <div class="ti-segs-track">
              ${Array.from({ length: st.maxLv }, (_, idx) => `<span class="ti-seg-step ${idx < st.doneLv ? "filled" : ""}"></span>`).join("")}
            </div>
            <div style="font-size:12px;color:var(--ti-gold);margin-top:auto">
              ${st.doneLv >= st.maxLv ? "Fully upgraded ✓" : `View level ${nextLv} requirements →`}
            </div>
          </button>
        `;
      }).join("");
      g.querySelectorAll("[data-open-st]").forEach(b => b.addEventListener("click", () => {
        selectedStation = b.dataset.openSt;
        const st = stations.find(x => x.station === selectedStation);
        activeStageLv = Math.min(st.maxLv, st.doneLv + 1) || 1;
        renderStationDetail(st);
      }));
    };

    container.querySelector("#hd-q")?.addEventListener("input", (e) => { search = e.target.value; drawStations(); });
    container.querySelectorAll("[data-hdf]").forEach(b => b.addEventListener("click", () => {
      filter = b.dataset.hdf;
      container.querySelectorAll("[data-hdf]").forEach(x => x.classList.toggle("active", x.dataset.hdf === filter));
      drawStations();
    }));

    drawStations();
  }

  renderDirectory();
};

/* ================= 6. CRAFTING ================= */
window.TTCViews.renderCraftingView = async function (container) {
  const data = await window.pywebview.api.get_hideout_and_flea_data();
  const crafts = data.crafts || [];
  let station = "Todas", q = "", limit = 36;
  const stations = ["Todas", ...new Set(crafts.map(c => c.station).filter(Boolean))];
  const cntMap = {};
  for (const c of crafts) cntMap[c.station] = (cntMap[c.station] || 0) + 1;

  container.innerHTML = `
    <section class="ti-page-hero">
      <div class="ti-page-hero-left">
        <div class="ti-hero-icon-sq">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M9 3h6v4l4 8a3 3 0 0 1-2.7 4.3H7.7A3 3 0 0 1 5 15l4-8V3z"/></svg>
        </div>
        <div style="min-width:0;flex:1">
          <div class="ti-eyebrow">ECONOMY / CRAFTING</div>
          <h1 class="ti-page-title">Crafting</h1>
          <p class="ti-page-sub">${crafts.length} recetas oficiales del Hideout por estación y nivel para fabricar ítems FiR y equipamiento.</p>
        </div>
      </div>
    </section>

    <div class="ti-panel" style="margin-bottom:16px">
      <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
        <input class="ti-input" id="cr-q" value="" placeholder="Buscar receta, ingrediente o resultado…" style="flex:1;min-width:220px" />
        <span id="cr-count" style="font-size:12px;color:var(--ti-text-dim)">${crafts.length} recetas</span>
      </div>
      <div class="ti-pill-row">
        ${stations.map(s => `<button class="ti-pill ${station === s ? "active" : ""}" data-crst="${escapeHtml(s)}" type="button">${escapeHtml(s)} (${s === "Todas" ? crafts.length : (cntMap[s] || 0)})</button>`).join("")}
      </div>
    </div>

    <div id="cr-grid-wrap"></div>
  `;

  function drawCrafts() {
    const ql = q.trim().toLowerCase();
    const list = crafts.filter(c =>
      (station === "Todas" || c.station === station)
      && (!ql || `${c.output} ${c.station} ${c.inputs} ${c.usage}`.toLowerCase().includes(ql))
    );
    container.querySelector("#cr-count").textContent = `${list.length} recetas`;
    const shown = list.slice(0, limit);
    const wrap = container.querySelector("#cr-grid-wrap");
    wrap.innerHTML = `
      <div class="ti-grid-2">
        ${shown.map(c => `
          <div class="ti-subcard" style="flex-direction:row;align-items:center;gap:14px">
            <div class="ti-thumb-box" style="width:64px;height:64px"><img src="${escapeHtml(c.icon_url)}" alt="${escapeHtml(c.name || "Ropa táctica")}" loading="lazy" decoding="async" onerror="this.style.visibility='hidden'" /></div>
            <div style="flex:1;min-width:0">
              <div style="font-size:11.5px;color:var(--ti-green);font-weight:700">${escapeHtml(c.station)} Nv.${c.level} · ${escapeHtml(c.category)}</div>
              <strong style="font-size:15px;color:var(--ti-text)">${escapeHtml(c.output)}</strong>
              <div style="font-size:12.5px;color:var(--ti-text-soft);margin-top:3px">Inputs: ${escapeHtml(c.inputs)}</div>
              ${c.usage ? `<div style="font-size:12px;color:var(--ti-text-dim);margin-top:2px">${escapeHtml(c.usage)}</div>` : ""}
            </div>
          </div>
        `).join("")}
      </div>
      ${list.length > limit ? `<div style="margin-top:16px;text-align:center"><button class="ti-btn-dark" id="cr-more" type="button">Mostrar más (${list.length - limit} restantes)</button></div>` : ""}
    `;
    wrap.querySelector("#cr-more")?.addEventListener("click", () => { limit += 36; drawCrafts(); });
  }

  container.querySelector("#cr-q")?.addEventListener("input", (e) => { q = e.target.value; limit = 36; drawCrafts(); });
  container.querySelectorAll("[data-crst]").forEach(b => b.addEventListener("click", () => {
    station = b.dataset.crst; limit = 36;
    container.querySelectorAll("[data-crst]").forEach(x => x.classList.toggle("active", x.dataset.crst === station));
    drawCrafts();
  }));

  drawCrafts();
};

/* ================= BATTLE PASS TRACKER REUTILIZABLE (S2 & S1) ================= */
async function _renderBattlePassTrackerInto(targetEl, initialSeasonId = "s2") {
  let seasonId = initialSeasonId || "s2";
  let selectedPage = 1; // 1 = fila de 5 tarjetas (0 = todas)
  let statusFilter = "all"; // all | pending | tracked | done | ignored
  let openReqPickerLv = 0;
  let trackDaily = true;
  let bpData = await window.pywebview.api.get_battle_pass_tracker_data(seasonId);

  function draw() {
    const isEn = window.TTC_LANG === "en";
    const sum = bpData.summary || {};
    const daily = bpData.daily || {};
    const docs = bpData.docs || [];
    const pages = bpData.pages || [];
    const rewards = bpData.rewards || [];
    const recMaps = bpData.recommended_maps || [];
    const seasonsMeta = bpData.seasons_meta || [];
    const dailyLimits = bpData.daily_limits || {};
    const dailyPct = daily.limit ? Math.min(100, Math.round((daily.found / daily.limit) * 100)) : 0;
    const activePgInfo = selectedPage ? pages.find(p => p.page === selectedPage) : null;

    const shownRewards = rewards.filter(rw => {
      if (selectedPage && rw.page !== selectedPage) return false;
      if (statusFilter === "pending" && (rw.claimed || rw.ignored)) return false;
      if (statusFilter === "tracked" && !rw.tracked) return false;
      if (statusFilter === "done" && !rw.claimed) return false;
      if (statusFilter === "ignored" && !rw.ignored) return false;
      return true;
    });

    targetEl.innerHTML = `
      <div class="ti-panel" style="margin-bottom:14px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
            <div class="ti-seg-tabs">
              ${seasonsMeta.map(sm => `
                <button class="ti-seg-btn ${sm.id === seasonId ? "active" : ""}" data-bpt-season="${escapeHtml(sm.id)}" type="button">${escapeHtml(sm.short_name)} (${sm.total_docs})</button>
              `).join("")}
            </div>
            <div class="ti-seg-tabs">
              ${Object.entries(dailyLimits).map(([mk, mv]) => `
                <button class="ti-seg-btn ${daily.mode === mk ? "active" : ""}" data-bpt-mode="${escapeHtml(mk)}" type="button">${escapeHtml(mv.label)} · ${mv.limit}/día</button>
              `).join("")}
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
            <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--ti-text-soft);cursor:pointer">
              <input type="checkbox" id="bpt-track-daily" ${trackDaily ? "checked" : ""} style="accent-color:var(--ti-gold)" />
              ${isEn ? "Auto +1 daily cap" : "Sumar al cupo diario"}
            </label>
            <button class="ti-btn-dark" id="bpt-open-docsmap" type="button" style="height:30px">tarkovdocsmap.com ↗</button>
          </div>
        </div>
      </div>

      <div class="ti-grid-4" style="margin-bottom:14px">
        <div class="ti-kpi-box">
          <div class="ti-kpi-lbl">${isEn ? "Rewards Claimed" : "Premios Reclamados"}</div>
          <div class="ti-kpi-num green">${sum.claimed_count || 0} / ${sum.rewards_total || 50}</div>
          <div class="ti-progress-track" style="margin-top:6px"><div class="ti-progress-fill" style="width:${sum.pct_rewards || 0}%"></div></div>
        </div>
        <div class="ti-kpi-box">
          <div class="ti-kpi-lbl">${isEn ? "Docs Missing" : "Docs Faltantes"}</div>
          <div class="ti-kpi-num">${sum.docs_net_missing ?? 0}</div>
          <div class="ti-kpi-sub">${sum.docs_in_stash || 0} ${isEn ? "in stash" : "en alijo"} · ${sum.docs_remaining_needed || 0} ${isEn ? "needed" : "req."}</div>
        </div>
        <div class="ti-kpi-box">
          <div class="ti-kpi-lbl">${isEn ? `Daily Cap (${daily.label || ""})` : `Cupo Diario (${daily.label || ""})`}</div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
            <div class="ti-kpi-num blue">${daily.found || 0} / ${daily.limit || 25}</div>
            <div style="display:flex;gap:4px">
              <button class="ti-btn-dark" id="bpt-day-dec" type="button" style="height:26px;padding:0 8px">−</button>
              <button class="ti-btn-dark" id="bpt-day-inc" type="button" style="height:26px;padding:0 8px">+</button>
              <button class="ti-btn-dark" id="bpt-day-reset" type="button" style="height:26px;padding:0 8px" title="${isEn ? "Reset daily count" : "Reiniciar cupo diario"}">↺</button>
            </div>
          </div>
          <div class="ti-progress-track" style="margin-top:6px"><div class="ti-progress-fill" style="width:${dailyPct}%"></div></div>
        </div>
        <div class="ti-kpi-box">
          <div class="ti-kpi-lbl">${isEn ? "5→1 Exchanges" : "Intercambios 5→1"}</div>
          <div class="ti-kpi-num">${sum.exchange_5_to_1_available || 0}</div>
          <div class="ti-kpi-sub">+${sum.classified_wildcards || 0} Classified (${isEn ? "wildcard" : "comodín"})</div>
        </div>
      </div>

      <div class="ti-panel" style="margin-bottom:14px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:6px">
          <div>
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-green)">${isEn ? `BATTLE PASS REWARDS (${pages.length} PAGES · ${rewards.length} CARDS)` : `PREMIOS DEL PASE (${pages.length} PÁGINAS · ${rewards.length} TARJETAS)`}</div>
            <div style="font-size:12px;color:var(--ti-text-muted)">${isEn ? "Click any card artwork to zoom. Mark rewards Tracked, Ignored or Complete." : "Clic en la imagen para hacer zoom. Marcá premios como Track, Ignore o Complete."}</div>
          </div>
          ${activePgInfo ? `
            <button class="ti-btn-dark" id="bpt-toggle-page" type="button" style="height:30px">
              ${activePgInfo.complete ? (isEn ? "Unclaim page" : "Desmarcar página") : (isEn ? "Claim full page" : "Marcar página completa")}
            </button>
          ` : ""}
        </div>

        <div class="ti-pill-row" style="margin-bottom:8px">
          <button class="ti-pill ${selectedPage === 0 ? "active" : ""}" data-bpt-pg="0" type="button">${isEn ? "All" : "Todas"}</button>
          ${pages.map(pg => `
            <button class="ti-pill ${selectedPage === pg.page ? "active" : ""}" data-bpt-pg="${pg.page}" type="button">
              ${pg.complete ? "✓ " : (pg.unlocked ? "" : "🔒 ")}Pág. ${pg.page} (${pg.claimed}/${pg.total})
            </button>
          `).join("")}
        </div>

        <div class="ti-pill-row" style="margin-bottom:12px">
          <button class="ti-pill ${statusFilter === "all" ? "active" : ""}" data-bpt-sf="all" type="button">${isEn ? "All" : "Todos"}</button>
          <button class="ti-pill ${statusFilter === "pending" ? "active" : ""}" data-bpt-sf="pending" type="button">${isEn ? "Pending" : "Pendientes"}</button>
          <button class="ti-pill ${statusFilter === "tracked" ? "active" : ""}" data-bpt-sf="tracked" type="button">★ Track (${sum.tracked_count || 0})</button>
          <button class="ti-pill ${statusFilter === "done" ? "active" : ""}" data-bpt-sf="done" type="button">✓ ${isEn ? "Complete" : "Completos"} (${sum.claimed_count || 0})</button>
          <button class="ti-pill ${statusFilter === "ignored" ? "active" : ""}" data-bpt-sf="ignored" type="button">✕ ${isEn ? "Ignored" : "Ignorados"} (${sum.ignored_count || 0})</button>
        </div>

        ${shownRewards.length ? `
          <div class="bp-cards-grid">
            ${shownRewards.map(rw => {
              const code = rw.code || `${seasonId.toUpperCase()}-${rw.level}`;
              const reqs = rw.requirements || [];
              const pickerOpen = openReqPickerLv === rw.level;
              const cls = [
                "bp-card",
                rw.claimed ? "is-done" : "",
                rw.tracked && !rw.claimed ? "is-tracked" : "",
                rw.ignored ? "is-ignored" : "",
              ].filter(Boolean).join(" ");
              return `
                <article class="${cls}">
                  <div class="bp-card-art" data-bpt-zoom="${escapeHtml(rw.icon_url || "")}" data-bpt-title="${escapeHtml(rw.name)}" data-bpt-sub="${escapeHtml(code)} · Pág. ${rw.page} · ${escapeHtml(rw.type || "")} · ${rw.cost} docs">
                    <img src="${escapeHtml(rw.icon_url || "")}" alt="${escapeHtml(rw.name)}" loading="lazy" decoding="async" />
                    <button class="bp-track-btn ${rw.tracked ? "active" : ""}" data-bpt-track="${rw.level}" type="button" title="${rw.tracked ? "Dejar de seguir" : "Seguir objetivo"}">${rw.tracked ? "★ Tracked" : "Track"}</button>
                  </div>
                  <div class="bp-card-body">
                    <div class="bp-code-row">
                      <span class="bp-code-pill ${seasonId === "s1" ? "is-s1" : ""}">${escapeHtml(code)}</span>
                      <span class="bp-cost-lbl">${rw.cost} docs</span>
                    </div>
                    <div class="bp-card-title">${escapeHtml(rw.name)}</div>

                    <div class="bp-reqs-block">
                      <span class="bp-reqs-lbl">${isEn ? "Required documents" : "Documentos requeridos"}</span>
                      <div class="bp-reqs-row">
                        ${reqs.map(rq => `
                          <span class="bp-req-chip" title="${escapeHtml(isEn ? rq.name : rq.name_es)}">
                            <span class="bp-req-dot" style="background:${escapeHtml(rq.color || "#c2b28b")}"></span>
                            <span class="bp-req-chip-txt">${rq.count}× ${escapeHtml((isEn ? rq.name : rq.name_es).split(" ")[0])}</span>
                            <button class="bp-req-del" data-bpt-reqdel="${rw.level}" data-bpt-docid="${escapeHtml(rq.doc_id)}" type="button" title="Quitar">×</button>
                          </span>
                        `).join("")}
                        <button class="bp-req-add-btn" data-bpt-reqopen="${rw.level}" type="button" title="${isEn ? "Add required document" : "Agregar documento requerido"}">+</button>
                      </div>
                      ${pickerOpen ? `
                        <div class="bp-req-picker" data-bpt-picker="${rw.level}">
                          <select class="ti-select" data-bpt-reqsel="${rw.level}" style="width:100%;height:28px;font-size:11px;padding:0 6px">
                            ${docs.map(d => `<option value="${escapeHtml(d.id)}">${escapeHtml(isEn ? d.name : d.name_es)}</option>`).join("")}
                          </select>
                          <div style="display:flex;gap:5px;align-items:center">
                            <input class="ti-input" data-bpt-reqcnt="${rw.level}" type="number" min="1" max="99" value="1" style="width:52px;height:26px;font-size:11px;text-align:center;padding:0 4px" />
                            <button class="ti-btn-gold" data-bpt-reqsave="${rw.level}" type="button" style="flex:1;height:26px;padding:0 8px;font-size:11px;justify-content:center">${isEn ? "Add" : "Añadir"}</button>
                            <button class="ti-btn-dark" data-bpt-reqclose="1" type="button" style="height:26px;padding:0 7px;font-size:11px">✕</button>
                          </div>
                        </div>
                      ` : ""}
                    </div>

                    <div class="bp-card-actions">
                      <button class="bp-ignore-btn ${rw.ignored ? "active" : ""}" data-bpt-ign="${rw.level}" type="button">${rw.ignored ? (isEn ? "Ignored" : "Ignorado") : (isEn ? "✕ Ignore" : "✕ Ignorar")}</button>
                      <button class="bp-complete-btn ${rw.claimed ? "active" : ""}" data-bpt-rw="${rw.level}" type="button">${rw.claimed ? (isEn ? "Completed ✓" : "Completo ✓") : (isEn ? "Mark Complete ✓" : "Completar ✓")}</button>
                    </div>
                  </div>
                </article>
              `;
            }).join("")}
          </div>
        ` : `<div style="text-align:center;padding:28px;color:var(--ti-text-muted);font-size:13px">${isEn ? "No rewards match this filter." : "No hay premios para este filtro."}</div>`}
      </div>

      <div class="ti-panel" style="margin-bottom:14px">
        <div class="ti-eyebrow" style="margin:0 0 8px;color:var(--ti-gold)">${isEn ? "DOCUMENT INVENTORY (OFFLINE SQLITE)" : "STOCK DE DOCUMENTOS (GUARDADO EN SQLITE)"}</div>
        <div class="ti-grid-3">
          ${docs.map(d => {
            const pct = d.target ? Math.min(100, Math.round((d.collected / d.target) * 100)) : 0;
            return `
              <div class="ti-subcard" style="border-top:3px solid ${escapeHtml(d.color || "#c2b28b")};gap:6px">
                <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px">
                  <div style="min-width:0">
                    <strong style="color:${escapeHtml(d.color || "var(--ti-gold)")};font-size:13.5px">${escapeHtml(isEn ? d.name : d.name_es)}</strong>
                    <div style="font-size:11px;color:var(--ti-text-muted);margin-top:2px">${escapeHtml((d.maps || []).join(" · "))}</div>
                  </div>
                  <strong style="font-family:var(--font-mono);font-size:16px;color:var(--ti-text);white-space:nowrap">${d.collected}${d.target ? `<span style="font-size:11px;color:var(--ti-text-dim)">/${d.target}</span>` : ""}</strong>
                </div>
                ${d.target ? `<div class="ti-progress-track"><div class="ti-progress-fill" style="width:${pct}%"></div></div>` : ""}
                <div style="display:flex;gap:5px;justify-content:flex-end;margin-top:2px;flex-wrap:wrap">
                  <button class="ti-btn-dark" data-bpt-doc="${escapeHtml(d.id)}" data-delta="-1" type="button" style="height:26px;padding:0 9px">−1</button>
                  <button class="ti-btn-dark" data-bpt-doc="${escapeHtml(d.id)}" data-delta="1" type="button" style="height:26px;padding:0 9px">+1</button>
                  <button class="ti-btn-dark" data-bpt-doc="${escapeHtml(d.id)}" data-delta="5" type="button" style="height:26px;padding:0 9px">+5</button>
                </div>
              </div>
            `;
          }).join("")}
        </div>
      </div>

      ${recMaps.length ? `
        <div class="ti-panel">
          <div class="ti-eyebrow" style="margin:0 0 8px;color:var(--ti-blue)">${isEn ? "BEST MAPS TO FARM RIGHT NOW" : "MEJORES MAPAS PARA FARMEAR AHORA"}</div>
          <div style="display:flex;flex-wrap:wrap;gap:8px">
            ${recMaps.slice(0, 8).map(m => `
              <div class="ti-subcard" style="padding:8px 12px;gap:3px;min-width:170px;flex:1 1 170px">
                <div style="display:flex;align-items:center;justify-content:space-between;gap:6px">
                  <strong style="font-size:13px;color:var(--ti-text)">${escapeHtml(m.map)}</strong>
                  <span class="ti-badge gold">${m.doc_count} ${m.doc_count === 1 ? "tipo" : "tipos"}</span>
                </div>
                <div style="display:flex;gap:4px;align-items:center;margin-top:2px;min-width:0;overflow:hidden">
                  ${(m.doc_colors || []).map(c => `<span style="width:9px;height:9px;flex-shrink:0;border-radius:50%;background:${escapeHtml(c)};display:inline-block"></span>`).join("")}
                  <span style="flex:1;min-width:0;font-size:10.5px;color:var(--ti-text-muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${escapeHtml((m.doc_names || []).join(", "))}</span>
                </div>
              </div>
            `).join("")}
          </div>
        </div>
      ` : ""}
    `;

    targetEl.querySelectorAll("[data-bpt-season]").forEach(btn => btn.addEventListener("click", async () => {
      seasonId = btn.dataset.bptSeason;
      selectedPage = 1;
      statusFilter = "all";
      openReqPickerLv = 0;
      bpData = await window.pywebview.api.get_battle_pass_tracker_data(seasonId);
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-mode]").forEach(btn => btn.addEventListener("click", async () => {
      await window.pywebview.api.set_season_pass_mode(btn.dataset.bptMode);
      bpData = await window.pywebview.api.get_battle_pass_tracker_data(seasonId);
      draw();
    }));
    targetEl.querySelector("#bpt-track-daily")?.addEventListener("change", (e) => {
      trackDaily = Boolean(e.target.checked);
    });
    targetEl.querySelector("#bpt-open-docsmap")?.addEventListener("click", () => {
      window.pywebview.api.open_external_url("https://tarkovdocsmap.com/");
    });
    targetEl.querySelector("#bpt-day-dec")?.addEventListener("click", async () => {
      bpData = await window.pywebview.api.set_battle_pass_daily_count(seasonId, Math.max(0, (daily.found || 0) - 1));
      draw();
    });
    targetEl.querySelector("#bpt-day-inc")?.addEventListener("click", async () => {
      bpData = await window.pywebview.api.set_battle_pass_daily_count(seasonId, (daily.found || 0) + 1);
      draw();
    });
    targetEl.querySelector("#bpt-day-reset")?.addEventListener("click", async () => {
      bpData = await window.pywebview.api.set_battle_pass_daily_count(seasonId, 0);
      draw();
      showToast(isEn ? "✓ Daily counter reset" : "✓ Cupo diario reiniciado");
    });
    targetEl.querySelectorAll("[data-bpt-doc]").forEach(btn => btn.addEventListener("click", async () => {
      const did = btn.dataset.bptDoc;
      const delta = Number(btn.dataset.delta || 0);
      const cur = (bpData.docs || []).find(x => x.id === did)?.collected || 0;
      const next = Math.max(0, cur + delta);
      bpData = await window.pywebview.api.set_battle_pass_doc_count(seasonId, did, next, trackDaily && delta > 0);
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-pg]").forEach(btn => btn.addEventListener("click", () => {
      selectedPage = Number(btn.dataset.bptPg || 0);
      openReqPickerLv = 0;
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-sf]").forEach(btn => btn.addEventListener("click", () => {
      statusFilter = btn.dataset.bptSf || "all";
      openReqPickerLv = 0;
      draw();
    }));
    targetEl.querySelector("#bpt-toggle-page")?.addEventListener("click", async () => {
      if (!activePgInfo) return;
      bpData = await window.pywebview.api.set_battle_pass_page_claimed(seasonId, activePgInfo.page, !activePgInfo.complete);
      draw();
    });
    targetEl.querySelectorAll("[data-bpt-zoom]").forEach(box => box.addEventListener("click", (e) => {
      if (e.target.closest("[data-bpt-track]")) return;
      e.stopPropagation();
      const src = box.dataset.bptZoom;
      if (src && window.openImageLightbox) {
        window.openImageLightbox(src, box.dataset.bptTitle || "Reward", box.dataset.bptSub || "");
      }
    }));
    targetEl.querySelectorAll("[data-bpt-track]").forEach(btn => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      bpData = await window.pywebview.api.toggle_battle_pass_tracked(seasonId, Number(btn.dataset.bptTrack));
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-ign]").forEach(btn => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      bpData = await window.pywebview.api.toggle_battle_pass_ignored(seasonId, Number(btn.dataset.bptIgn));
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-rw]").forEach(btn => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      bpData = await window.pywebview.api.toggle_battle_pass_reward(seasonId, Number(btn.dataset.bptRw));
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-reqopen]").forEach(btn => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const lv = Number(btn.dataset.bptReqopen);
      openReqPickerLv = openReqPickerLv === lv ? 0 : lv;
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-reqclose]").forEach(btn => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      openReqPickerLv = 0;
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-reqsave]").forEach(btn => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const lv = Number(btn.dataset.bptReqsave);
      const docSel = targetEl.querySelector(`[data-bpt-reqsel="${lv}"]`);
      const cntInp = targetEl.querySelector(`[data-bpt-reqcnt="${lv}"]`);
      if (!docSel) return;
      const cnt = Math.max(1, Math.min(99, Number(cntInp?.value || 1)));
      bpData = await window.pywebview.api.set_battle_pass_reward_req(seasonId, lv, docSel.value, cnt);
      openReqPickerLv = 0;
      draw();
    }));
    targetEl.querySelectorAll("[data-bpt-reqdel]").forEach(btn => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      bpData = await window.pywebview.api.set_battle_pass_reward_req(seasonId, Number(btn.dataset.bptReqdel), btn.dataset.bptDocid, 0);
      draw();
    }));
  }

  draw();
}

/* ================= 7. KORD BREACH — DOCUMENTOS DEL PASE (RESTAURADO) ================= */
window.TTCViews.renderSeasonDocsView = async function (container) {
  const data = await window.pywebview.api.get_season_pass_docs_data();
  let viewMode = "kordmap"; // kordmap | offline | tracker
  let mapFilter = "Todos";

  function render() {
    const isEn = window.TTC_LANG === "en";
    const meta = data.meta || {};
    const allMaps = ["Todos", ...(data.map_guides || []).map(g => g.map)];
    const visibleDocs = (data.docs || []).filter(d => mapFilter === "Todos" || (d.maps || []).includes(mapFilter) || d.id === "classified_docs");
    const visibleMapGuides = (data.map_guides || []).filter(g => mapFilter === "Todos" || g.map === mapFilter);

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">SEASON 1 · KORD BREACH INTERACTIVE MAP</div>
            <h1 class="ti-page-title">Kord Breach (Docs)</h1>
            <p class="ti-page-sub">${isEn ? "Persistent interactive document map, offline guide & Battle Pass tracker · S1 daily limit: 40 / 25 / 15." : "Mapa interactivo de documentos, guía offline y tracker del Pase · Límite S1: 40 / 25 / 15."}</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs">
            <button class="ti-seg-btn ${viewMode === "kordmap" ? "active" : ""}" id="bp-mode-kord" type="button">${isEn ? "Interactive Map (kordmap.wiki)" : "Mapa Interactivo (kordmap.wiki)"}</button>
            <button class="ti-seg-btn ${viewMode === "offline" ? "active" : ""}" id="bp-mode-off" type="button">${isEn ? "Offline Map Guide" : "Guía Offline por Mapa"}</button>
            <button class="ti-seg-btn ${viewMode === "tracker" ? "active" : ""}" id="bp-mode-trk" type="button">${isEn ? "Battle Pass Tracker" : "Tracker del Pase"}</button>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            ${viewMode === "kordmap" ? `<button class="ti-btn-dark" id="bp-reload-iframe" type="button" style="height:32px">${isEn ? "Reload" : "Recargar"}</button>` : ""}
            <button class="ti-btn-dark" data-bp-ext="https://kordmap.wiki/" type="button" style="height:32px">kordmap.wiki ↗</button>
            <button class="ti-btn-dark" data-bp-ext="https://tarkovdocsmap.com/" type="button" style="height:32px">tarkovdocsmap.com ↗</button>
          </div>
        </div>
      </section>

      ${viewMode === "kordmap" ? `
        <div class="ti-panel" style="padding:0;overflow:hidden;height:calc(100vh - 235px);min-height:580px">
          <iframe id="kordmap-iframe" src="https://kordmap.wiki/" style="width:100%;height:100%;border:0;background:var(--ti-inset)" allow="fullscreen" referrerpolicy="no-referrer"></iframe>
        </div>
      ` : viewMode === "tracker" ? `
        <div id="bp-docs-tracker-host"></div>
      ` : `
        <div class="ti-panel" style="margin-bottom:16px">
          <div class="ti-pill-row">${allMaps.map(m => `<button class="ti-pill ${m === mapFilter ? "active" : ""}" data-bpmap="${escapeHtml(m)}" type="button">${escapeHtml(m)}</button>`).join("")}</div>
          <div style="font-size:12.5px;color:var(--ti-text-muted)">${escapeHtml(isEn ? (meta.personal_loot_note_en || meta.personal_loot_note_es || "") : (meta.personal_loot_note_es || ""))}</div>
        </div>
        <div class="ti-grid-2" style="margin-bottom:16px">
          ${visibleMapGuides.map(g => `
            <div class="ti-subcard">
              <strong style="color:var(--ti-gold);font-size:15px">${escapeHtml(g.map)}</strong>
              <div style="font-size:13px;color:var(--ti-text-soft);line-height:1.5">${escapeHtml(isEn ? (g.route_tip_en || g.route_tip_es) : g.route_tip_es)}</div>
            </div>
          `).join("")}
        </div>
        <div class="ti-grid-3">
          ${visibleDocs.map(d => `
            <div class="ti-subcard" style="border-top:3px solid ${escapeHtml(d.color || "#c2b28b")}">
              <strong style="color:${escapeHtml(d.color || "var(--ti-gold)")};font-size:14.5px">${escapeHtml(isEn ? (d.name || d.name_es) : d.name_es)}</strong>
              <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml((d.maps || []).join(" · "))}</div>
              <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.45">${escapeHtml(d.hotspots_es)}</div>
              ${d.keys_hint ? `<div style="font-size:11.5px;color:var(--ti-gold);margin-top:4px">${escapeHtml(d.keys_hint)}</div>` : ""}
            </div>
          `).join("")}
        </div>
      `}
    `;

    container.querySelector("#bp-mode-kord")?.addEventListener("click", () => { viewMode = "kordmap"; render(); });
    container.querySelector("#bp-mode-off")?.addEventListener("click", () => { viewMode = "offline"; render(); });
    container.querySelector("#bp-mode-trk")?.addEventListener("click", () => { viewMode = "tracker"; render(); });
    container.querySelector("#bp-reload-iframe")?.addEventListener("click", () => { const fr = container.querySelector("#kordmap-iframe"); if (fr) fr.src = fr.src; });
    container.querySelectorAll("[data-bpmap]").forEach(btn => btn.addEventListener("click", () => { mapFilter = btn.dataset.bpmap; render(); }));
    container.querySelectorAll("[data-bp-ext]").forEach(b => b.addEventListener("click", () => window.pywebview.api.open_external_url(b.dataset.bpExt)));
    const host = container.querySelector("#bp-docs-tracker-host");
    if (host) _renderBattlePassTrackerInto(host, "s1");
  }

  render();
};

/* ================= 8. SEASON 2: UNTAR CONTROL (PATCH 1.4.0.1) ================= */
window.TTCViews.renderSeason2UntarView = async function (container) {
  const data = await window.pywebview.api.get_season_pass_docs_data();
  let subTab = "overview"; // overview | tracker

  function render() {
    const isEn = window.TTC_LANG === "en";
    const s2 = data.season_2 || {};
    const pm = s2.personal_modifiers_summary || {};
    const bp = s2.battle_pass || {};
    const gps = s2.gps_navigator || {};
    const allSq = s2.seasonal_quests || [];
    const mainSq = allSq.filter(q => q.branch === "main");
    const dropSq = allSq.filter(q => q.branch === "winter_drops");
    const doneSq = allSq.filter(q => q.is_completed).length;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">PATCH ${escapeHtml(s2.patch_version || "1.4.0.1")} · SEASON 2 UNTAR CONTROL</div>
            <h1 class="ti-page-title">${escapeHtml(s2.season_name || "Season 2 — UNTAR Control")}</h1>
            <p class="ti-page-sub">${escapeHtml(isEn ? (s2.overview_en || "") : (s2.overview_es || ""))}</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs">
            <button class="ti-seg-btn ${subTab === "overview" ? "active" : ""}" id="s2-tab-ov" type="button">${isEn ? "Overview & Quests" : "Resumen & Quests"}</button>
            <button class="ti-seg-btn ${subTab === "tracker" ? "active" : ""}" id="s2-tab-bp" type="button">${isEn ? "Battle Pass Tracker" : "Battle Pass Tracker"}</button>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button class="ti-btn-gold" id="s2-go-eotl" type="button">End of the Line →</button>
            <button class="ti-btn-dark" id="s2-go-docs" type="button">${isEn ? "Open Docs Map (Kord)" : "Abrir Mapa Docs (Kord)"}</button>
          </div>
        </div>
      </section>

      ${subTab === "tracker" ? `<div id="s2-bp-tracker-host"></div>` : `
        <div class="ti-grid-4" style="margin-bottom:16px">
          <div class="ti-kpi-box"><div class="ti-kpi-lbl">${isEn ? "Release" : "Lanzamiento"}</div><div class="ti-kpi-num">${escapeHtml(s2.release_date || "2026-12-26")}</div><div class="ti-kpi-sub">Patch ${escapeHtml(s2.patch_version || "1.4.0.1")}</div></div>
          <div class="ti-kpi-box"><div class="ti-kpi-lbl">${isEn ? "Max Squad" : "Escuadra Máx."}</div><div class="ti-kpi-num green">${s2.squad_limit || 4} PMCs</div><div class="ti-kpi-sub">${isEn ? "Reduced from 5" : "Reducido de 5"}</div></div>
          <div class="ti-kpi-box"><div class="ti-kpi-lbl">Battle Pass</div><div class="ti-kpi-num blue">${bp.pages || 11} págs · ${bp.rewards || 50}</div><div class="ti-kpi-sub">${isEn ? "Shared PvP/PvE" : "Compartido PvP/PvE"}</div></div>
          <div class="ti-kpi-box"><div class="ti-kpi-lbl">${isEn ? "Personal Perks" : "Mod. Personales"}</div><div class="ti-kpi-num">${pm.positive_total || 31}+ / ${pm.negative_total || 25}−</div><div class="ti-kpi-sub">${pm.new_in_14 || 23} ${isEn ? "new + Randomize" : "nuevos + Randomize"}</div></div>
        </div>

        <div class="ti-panel" style="margin-bottom:16px">
          <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">${isEn ? "6 GLOBAL SEASONAL MODIFIERS" : "6 MODIFICADORES GLOBALES DE TEMPORADA"}</div>
          <div class="ti-grid-3" style="margin-top:8px">
            ${(s2.global_modifiers || []).map(mod => `
              <div class="ti-subcard" style="border-top:3px solid ${escapeHtml(mod.color || "#c2b28b")}">
                <strong style="color:${escapeHtml(mod.color || "var(--ti-gold)")};font-size:14.5px">${escapeHtml(mod.title)}</strong>
                <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.5">${escapeHtml(isEn ? mod.desc_en : mod.desc_es)}</div>
              </div>
            `).join("")}
          </div>
        </div>

        ${allSq.length ? `
          <div class="ti-panel" style="margin-bottom:16px">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:10px">
              <div>
                <div class="ti-eyebrow" style="margin:0;color:var(--ti-blue)">${isEn ? "SEASON 2: UNTAR CONTROL QUESTLINE" : "CADENA DE MISIONES SEASON 2: UNTAR CONTROL"}</div>
                <h2 class="ti-section-title" style="margin:2px 0 0;font-size:18px">${isEn ? "Main Chain (7) + Winter Drops 2027 (7)" : "Cadena Principal (7) + Rama Winter Drops 2027 (7)"}</h2>
              </div>
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <span class="ti-badge green">${doneSq} / ${allSq.length}</span>
                <button class="ti-btn-dark" id="s2-go-quests" type="button" style="height:30px">${isEn ? "Open Quests →" : "Abrir Quests →"}</button>
              </div>
            </div>

            <div class="ti-eyebrow" style="margin:4px 0 6px;color:var(--ti-gold)">${isEn ? "MAIN UNTAR CHAIN (7)" : "CADENA PRINCIPAL UNTAR (7)"}</div>
            <div class="ti-grid-2" style="margin-bottom:14px">
              ${mainSq.map(q => `
                <div class="ti-subcard ${q.is_completed ? "is-done" : ""}" style="gap:6px">
                  <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px">
                    <div>
                      <div style="font-size:11px;color:var(--ti-gold);font-weight:700">${escapeHtml(q.trader)} · ${escapeHtml(q.map)}${q.exp ? ` · +${Number(q.exp).toLocaleString("es-AR")} XP` : ""}</div>
                      <strong style="font-size:14px;color:var(--ti-text)">${escapeHtml(q.title)}</strong>
                    </div>
                    <button class="ti-check-btn ${q.is_completed ? "checked" : ""}" data-s2-qid="${q.quest_id}" type="button" title="${q.is_completed ? "Completada" : "Marcar completada"}">${window.TI.check}</button>
                  </div>
                  <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.45">${escapeHtml(isEn ? q.summary_en : q.summary_es)}</div>
                </div>
              `).join("")}
            </div>

            <div class="ti-eyebrow" style="margin:4px 0 6px;color:var(--ti-green)">${isEn ? "WINTER DROPS 2027 BRANCH (7)" : "RAMA WINTER DROPS 2027 (7)"}</div>
            <div class="ti-grid-2">
              ${dropSq.map(q => `
                <div class="ti-subcard ${q.is_completed ? "is-done" : ""}" style="gap:6px">
                  <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px">
                    <div>
                      <div style="font-size:11px;color:var(--ti-blue);font-weight:700">${escapeHtml(q.trader)} · ${escapeHtml(q.map)}${q.exp ? ` · +${Number(q.exp).toLocaleString("es-AR")} XP` : ""}</div>
                      <strong style="font-size:14px;color:var(--ti-text)">${escapeHtml(q.title)}</strong>
                    </div>
                    <button class="ti-check-btn ${q.is_completed ? "checked" : ""}" data-s2-qid="${q.quest_id}" type="button" title="${q.is_completed ? "Completada" : "Marcar completada"}">${window.TI.check}</button>
                  </div>
                  <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.45">${escapeHtml(isEn ? q.summary_en : q.summary_es)}</div>
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}

        <div class="ti-grid-2">
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-blue)">${escapeHtml(gps.name || "Bushhell ExfilTrack GPS Navigator")}</div>
            <div style="font-size:12px;color:var(--ti-gold);font-weight:700">${escapeHtml(gps.trader || "")} · ${escapeHtml(gps.slot || "")}</div>
            <ul style="margin:4px 0 0 18px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.6">
              ${(isEn ? (gps.how_to_use_en || []) : (gps.how_to_use_es || [])).map(line => `<li>${escapeHtml(line)}</li>`).join("")}
            </ul>
          </div>
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-green)">${isEn ? "PATCH 1.4.0.1 HIGHLIGHTS" : "NOVEDADES CLAVE PATCH 1.4.0.1"}</div>
            <div style="display:flex;flex-direction:column;gap:8px">
              ${(s2.patch_14_highlights || []).map(h => `
                <div style="display:flex;align-items:flex-start;gap:8px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.45">
                  <span class="ti-badge gold" style="flex-shrink:0">${escapeHtml(h.kind)}</span>
                  <span>${escapeHtml(isEn ? h.en : h.es)}</span>
                </div>
              `).join("")}
            </div>
          </div>
        </div>
      `}
    `;

    container.querySelector("#s2-tab-ov")?.addEventListener("click", () => { subTab = "overview"; render(); });
    container.querySelector("#s2-tab-bp")?.addEventListener("click", () => { subTab = "tracker"; render(); });
    container.querySelector("#s2-go-eotl")?.addEventListener("click", () => window.switchTab?.("end_of_the_line"));
    container.querySelector("#s2-go-docs")?.addEventListener("click", () => window.switchTab?.("season_docs"));
    container.querySelector("#s2-go-quests")?.addEventListener("click", () => window.switchTab?.("quests"));
    container.querySelectorAll("[data-s2-qid]").forEach(btn => btn.addEventListener("click", async () => {
      const qid = Number(btn.dataset.s2Qid);
      const res = await window.pywebview.api.toggle_quest_synced(qid);
      if (res?.ok) {
        const hit = (s2.seasonal_quests || []).find(x => x.quest_id === qid);
        if (hit) hit.is_completed = res.is_completed;
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        showToast(res.is_completed ? "✓ Misión completada" : "↩ Misión desmarcada");
        render();
      }
    }));
    const bpHost = container.querySelector("#s2-bp-tracker-host");
    if (bpHost) _renderBattlePassTrackerInto(bpHost, "s2");
  }

  render();
};
