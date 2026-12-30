/* =====================================================================
   TTC — Vistas Modulares con Submenús y Stepper: Icebreaker & Terminal
   ===================================================================== */
window.TTCViews = window.TTCViews || {};

function _exIsEn() { return window.TTC_LANG === "en"; }
function _exPick(es, en) { return _exIsEn() ? (en || es || "") : (es || en || ""); }

function _lsGetSet(key, fallbackArr = []) {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return new Set(fallbackArr);
    const parsed = JSON.parse(raw);
    return new Set(Array.isArray(parsed) ? parsed : fallbackArr);
  } catch {
    return new Set(fallbackArr);
  }
}

function _lsSaveSet(key, setObj) {
  try {
    localStorage.setItem(key, JSON.stringify(Array.from(setObj)));
  } catch {
    // Ignorar errores de cuota
  }
}

function _lsGetStr(key, fallback = "") {
  try {
    return localStorage.getItem(key) || fallback;
  } catch {
    return fallback;
  }
}

function _lsSetStr(key, val) {
  try {
    localStorage.setItem(key, String(val || ""));
  } catch {
    // Ignorar
  }
}

function _bindZoomFigures(root) {
  root.querySelectorAll("[data-zoom-src]").forEach(fig => {
    fig.addEventListener("click", (e) => {
      e.stopPropagation();
      const src = fig.dataset.zoomSrc;
      const cap = fig.dataset.zoomTitle || "Reference";
      const sub = fig.dataset.zoomSub || "";
      if (window.openImageLightbox && src) window.openImageLightbox(src, cap, sub);
    });
  });
}

function _figureHtml(url, labelKind, caption, subtitle = "") {
  if (!url) return "";
  return `
    <div class="ti-ref-figure" data-zoom-src="${escapeHtml(url)}" data-zoom-title="${escapeHtml(caption || labelKind)}" data-zoom-sub="${escapeHtml(subtitle)}">
      <div class="ti-ref-figure-head">
        <span>${escapeHtml(labelKind)}</span>
        <span style="color:var(--ti-gold)">↗</span>
      </div>
      <div class="ti-ref-figure-img-wrap">
        <img class="ti-ref-figure-img" src="${escapeHtml(url)}" alt="${escapeHtml(caption)}" loading="lazy" />
        <span class="ti-ref-figure-zoom">⤢</span>
      </div>
      <div class="ti-ref-figure-cap">${escapeHtml(caption)}</div>
    </div>
  `;
}

const BOREAS_PHASES = [
  {
    id: "unlock",
    num: "01",
    title_es: "Desbloqueo & Transporte",
    title_en: "Unlock & Transport",
    range_lbl: "01–19",
    min: 1,
    max: 19,
  },
  {
    id: "boarding",
    num: "02",
    title_es: "Abordaje & Sala de Máquinas",
    title_en: "Boarding & Engine Room",
    range_lbl: "20–29",
    min: 20,
    max: 29,
  },
  {
    id: "superstructure",
    num: "03",
    title_es: "Superestructura & The Lab",
    title_en: "Superstructure & The Lab",
    range_lbl: "30–37",
    min: 30,
    max: 37,
  },
  {
    id: "upper_c1",
    num: "04",
    title_es: "Cubiertas Altas, Puente & C-1",
    title_en: "Upper Decks, Bridge & C-1",
    range_lbl: "38–54",
    min: 38,
    max: 54,
  },
  {
    id: "decode",
    num: "05",
    title_es: "Decodificación de Discos",
    title_en: "Hard Drive Decoding",
    range_lbl: "55–61",
    min: 55,
    max: 61,
  },
  {
    id: "evac",
    num: "06",
    title_es: "Evacuación del Científico",
    title_en: "Scientist Evacuation",
    range_lbl: "62–71",
    min: 62,
    max: 71,
  },
];

/* ==================== ICEBREAKER (SUBMENÚS + STEPPER POR FASES) ==================== */
window.TTCViews.renderIcebreakerView = async function (container) {
  const data = await window.pywebview.api.get_icebreaker_data();
  const meta = data.meta || {};
  const mode = String(meta.game_mode || "pvp").toUpperCase();
  const entryItem = data.entry_item || {};
  const bossesExt = data.bosses_extract || {};
  const engineSpawns = data.engine_keycard_spawns || [];
  const audioTape = data.audio_tape || {};
  const allSteps = data.walkthrough_steps || [];

  let activeTab = "access"; // "access" | "walkthrough" | "combat" | "keys"
  let activePhaseIdx = 0;
  let partyMode = "solo";
  let stepSearch = "";
  let prepChecks = _lsGetSet("ttc_ice_prep_checks");
  let stepChecks = _lsGetSet("ttc_ice_step_checks");

  const phaseSteps = (ph) => allSteps.filter(s => {
    const n = Number(s.num);
    return n >= ph.min && n <= ph.max;
  });

  function render() {
    const isEn = _exIsEn();
    const prepTotal = (data.boarding_checklist || []).length;
    const prepDone = (data.boarding_checklist || []).filter((_, i) => prepChecks.has(String(i))).length;
    const stepsDoneCount = allSteps.filter(s => stepChecks.has(String(s.num))).length;

    const tabs = [
      { id: "access", label: isEn ? `🚀 Access & Boarding (${prepDone}/${prepTotal})` : `🚀 Acceso & Embarque (${prepDone}/${prepTotal})` },
      { id: "walkthrough", label: isEn ? `🧭 Boreas Walkthrough (${stepsDoneCount}/${allSteps.length})` : `🧭 Recorrido Boreas (${stepsDoneCount}/${allSteps.length})` },
      { id: "combat", label: isEn ? "⚔️ Combat & Extraction" : "⚔️ Combate & Extracción" },
      { id: "keys", label: isEn ? "🔑 Keys, Spawns & Audio Tape" : "🔑 Llaves, Spawns & Audio Tape" },
    ];

    container.innerHTML = `
      <div class="ti-view">
        <div class="ti-top-crumb-bar">
          <button class="ti-crumb-pill gold" id="ice-back-story" type="button">← ${isEn ? "Back to Main Story" : "Volver a Historia Principal"}</button>
          <span class="ti-crumb-pill" style="cursor:default">Expedition · ${escapeHtml(mode)}</span>
          <span class="ti-crumb-pill" style="cursor:default">Icebreaker · Boreas</span>
        </div>

        <div class="ti-editorial-hero is-compact">
          <img class="ti-editorial-hero-bg" src="${escapeHtml(meta.banner_url || "")}" alt="" />
          <div class="ti-editorial-hero-scrim"></div>
          <div class="ti-editorial-hero-inner">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
              <div>
                <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">${escapeHtml(meta.eyebrow || "EXPEDITION INTELLIGENCE")} / ${escapeHtml(mode)}</div>
                <h1 class="ti-page-title" style="margin:2px 0 0 0">${escapeHtml(meta.title || "Icebreaker")}</h1>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="ti-btn-dark" id="ice-open-map-btn" type="button">${isEn ? "Full map" : "Mapa completo"} ⤢</button>
                <button class="ti-btn-dark" id="ice-open-term-btn" type="button">Terminal ›</button>
              </div>
            </div>
            <p class="ti-page-sub" style="max-width:780px;margin:0;font-size:13px">${escapeHtml(_exPick(meta.subtitle_es, meta.subtitle_en))}</p>
            <div class="ti-hero-stats-grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
              ${(meta.hero_stats || []).map(st => `
                <div class="ti-stat-chip">
                  <span class="ti-stat-chip-lbl">${escapeHtml(_exPick(st.label_es, st.label_en))}</span>
                  <span class="ti-stat-chip-val">${escapeHtml(_exPick(st.value_es, st.value_en))}</span>
                </div>
              `).join("")}
            </div>
          </div>
        </div>

        <nav class="ti-ex-subnav" aria-label="Icebreaker sections">
          <div class="ti-ex-subtabs-row">
            ${tabs.map(t => `
              <button class="ti-ex-subtab ${activeTab === t.id ? "active" : ""}" data-ice-tab="${t.id}" type="button">${escapeHtml(t.label)}</button>
            `).join("")}
          </div>
          <button class="ti-btn-dark" id="ice-open-boreas-story" type="button" style="height:32px;font-size:12px">${isEn ? "Main Story Chapter ›" : "Capítulo Historia ›"}</button>
        </nav>

        <div id="ice-subview-body"></div>
      </div>
    `;

    const body = container.querySelector("#ice-subview-body");

    if (activeTab === "access") {
      body.innerHTML = `
        <div class="ti-view">
          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "BOARDING CHECKLIST · CLICK TO CHECK" : "EQUIPO DE EMBARQUE · CLIC PARA TILDAR"}</div>
                <h2 class="ti-section-title">${isEn ? "Before you board" : "Antes de abordar"} (${prepDone}/${prepTotal})</h2>
              </div>
              <button class="ti-btn-dark" id="ice-reset-prep" type="button" style="height:30px;font-size:12px">${isEn ? "Reset checklist" : "Reiniciar"}</button>
            </div>
            <div class="ti-grid-2">
              ${(data.boarding_checklist || []).map((it, idx) => {
                const chk = prepChecks.has(String(idx));
                return `
                  <button class="ti-check-item ${chk ? "is-checked" : ""}" data-ice-prep="${idx}" type="button">
                    <span class="ti-check-box">${chk ? "✓" : ""}</span>
                    <img class="ti-item-chip-ico" src="${escapeHtml(it.icon_url)}" alt="${escapeHtml(it.name)}" />
                    <div style="flex:1;min-width:0">
                      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
                        <strong style="font-size:14px;color:var(--ti-text)">${escapeHtml(it.name)}</strong>
                        <span class="ti-badge gold">${escapeHtml(it.qty_active || it.qty_pvp)}</span>
                      </div>
                      <div style="font-size:12px;color:var(--ti-text-muted);margin-top:2px">${escapeHtml(_exPick(it.note_es, it.note_en))}</div>
                    </div>
                  </button>
                `;
              }).join("")}
            </div>
            <div class="ti-callout warn">
              <div>${escapeHtml(_exPick(bossesExt.no_insurance_es, bossesExt.no_insurance_en))}</div>
            </div>
          </div>

          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "ACCESS & REPEAT VISITS" : "ACCESO Y VISITAS REPETIDAS"}</div>
                <h2 class="ti-section-title">${isEn ? "How to get to Icebreaker" : "Cómo llegar al Icebreaker"}</h2>
              </div>
              <span class="ti-badge gold">Boreas Storyline</span>
            </div>

            <div class="ti-grid-3">
              ${(data.access_steps || []).map(st => `
                <div class="ti-subcard" style="justify-content:space-between">
                  <div style="display:flex;flex-direction:column;gap:8px">
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px">
                      <span class="ti-badge gold">${escapeHtml(st.num)}</span>
                      <span class="ti-badge">${escapeHtml(st.tag || "")}</span>
                    </div>
                    <strong style="font-size:15px;color:var(--ti-text)">${escapeHtml(_exPick(st.title_es, st.title_en))}</strong>
                    <p style="margin:0;font-size:12.5px;color:var(--ti-text-soft);line-height:1.5">${escapeHtml(_exPick(st.detail_es, st.detail_en))}</p>
                  </div>
                  ${(st.gallery || []).length ? `
                    <div style="display:grid;grid-template-columns:repeat(${Math.min(2, st.gallery.length)},minmax(0,1fr));gap:6px;margin-top:8px">
                      ${st.gallery.map(im => `
                        <img src="${escapeHtml(im.url)}" alt="${escapeHtml(im.caption)}" data-zoom-src="${escapeHtml(im.url)}" data-zoom-title="${escapeHtml(im.caption)}" style="width:100%;height:88px;object-fit:cover;border-radius:6px;border:1px solid var(--ti-border);cursor:zoom-in" loading="lazy" />
                      `).join("")}
                    </div>
                  ` : ""}
                </div>
              `).join("")}
            </div>

            <div class="ti-item-chip" style="border-color:rgba(215,185,129,0.45);background:rgba(215,185,129,0.06)">
              <img class="ti-item-chip-ico" src="${escapeHtml(entryItem.icon_url || "/cache/gear/rew_toolset.png")}" alt="${escapeHtml(entryItem.name || "")}" style="width:54px;height:54px" />
              <div style="flex:1;min-width:0">
                <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">${escapeHtml(_exPick(entryItem.kicker_es, entryItem.kicker_en))}</div>
                <strong style="font-size:15.5px;color:var(--ti-text)">${escapeHtml(entryItem.name || "Sudak-Tudak marine repair kit")}</strong>
                <div style="font-size:12.5px;color:var(--ti-text-soft);margin-top:2px">${escapeHtml(_exPick(entryItem.desc_es, entryItem.desc_en))}</div>
              </div>
            </div>

            <div class="ti-subcard" style="gap:10px">
              <div class="ti-section-head">
                <div>
                  <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">RAGMAN · INITIAL QUEST</div>
                  <h3 style="margin:2px 0 0 0;font-size:16px;color:var(--ti-text)">Pay the Fare!</h3>
                </div>
                <span class="ti-badge green">${escapeHtml(mode)}: ${meta.kit_reward_count || 5} kits</span>
              </div>
              <div class="ti-grid-3">
                ${(data.fare_items || []).map(it => `
                  <div class="ti-item-chip">
                    <img class="ti-item-chip-ico" src="${escapeHtml(it.icon_url)}" alt="${escapeHtml(it.name)}" />
                    <div style="flex:1;min-width:0">
                      <strong style="font-size:13.5px;color:var(--ti-text)">${escapeHtml(it.name)}</strong>
                      <div style="font-size:11.5px;color:var(--ti-gold);font-weight:700">${escapeHtml(it.qty)}</div>
                      <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(_exPick(it.note_es, it.note_en))}</div>
                    </div>
                  </div>
                `).join("")}
              </div>
            </div>
          </div>

          ${(data.achievements || []).length ? `
            <div class="ti-card">
              <div class="ti-section-head">
                <div>
                  <div class="ti-eyebrow">${isEn ? "EXPEDITION MILESTONES" : "HITOS DE EXPEDICIÓN"}</div>
                  <h2 class="ti-section-title">${isEn ? "Related achievements" : "Logros relacionados"}</h2>
                </div>
                <span class="ti-badge gold">LEGENDARY</span>
              </div>
              <div class="ti-grid-2">
                ${data.achievements.map(a => `
                  <div class="ti-subcard" style="flex-direction:row;align-items:center;gap:14px">
                    ${window.TI.achBadgeHtml(a)}
                    <div style="flex:1;min-width:0">
                      <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">${escapeHtml(String(a.rarity || "Legendary").toUpperCase())}</div>
                      <strong style="font-size:15px;color:var(--ti-text)">${escapeHtml(a.name)}</strong>
                      <div style="font-size:12.5px;color:var(--ti-text-muted);margin-top:2px">${escapeHtml(a.description || "")}</div>
                    </div>
                  </div>
                `).join("")}
              </div>
            </div>
          ` : ""}
        </div>
      `;
    } else if (activeTab === "walkthrough") {
      const q = stepSearch.trim().toLowerCase();
      const curPhase = BOREAS_PHASES[activePhaseIdx] || BOREAS_PHASES[0];
      const shownSteps = q
        ? allSteps.filter(s => `${s.num} ${s.title} ${s.title_es || ""} ${s.walkthrough_es || ""} ${s.walkthrough_en || ""}`.toLowerCase().includes(q))
        : phaseSteps(curPhase);

      body.innerHTML = `
        <div class="ti-view">
          <div class="ti-card" style="padding:14px 18px">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
              <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
                <button class="ti-btn-gold" id="ice-walk-map-btn" type="button">🗺️ ${isEn ? "Open Boreas Map" : "Abrir Mapa Boreas"} ⤢</button>
                <div style="display:flex;gap:6px;flex-wrap:wrap">
                  <button class="ti-crumb-pill" id="ice-go-bosses-1" type="button">Scavs ›</button>
                  <button class="ti-crumb-pill" id="ice-go-bosses-2" type="button">Rogues ›</button>
                  <button class="ti-crumb-pill" id="ice-go-bosses-3" type="button">Black Division ›</button>
                </div>
              </div>
              <input class="ti-input" id="ice-step-search" value="${escapeHtml(stepSearch)}" placeholder="${isEn ? "Search step, keycard, code..." : "Buscar paso, tarjeta, código..."}" style="min-width:240px;max-width:340px;height:34px" />
            </div>
          </div>

          <div class="ti-stepper-layout">
            <aside class="ti-stepper-rail">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding-bottom:6px;border-bottom:1px solid var(--ti-divider)">
                <div>
                  <div class="ti-eyebrow" style="margin:0">${isEn ? "BOREAS PHASES" : "FASES DE BOREAS"}</div>
                  <strong style="font-size:13.5px;color:var(--ti-text)">${stepsDoneCount} / ${allSteps.length} ${isEn ? "steps" : "pasos"}</strong>
                </div>
                <button class="ti-btn-dark" id="ice-reset-steps" type="button" style="height:26px;padding:0 8px;font-size:11px">${isEn ? "Reset" : "Reiniciar"}</button>
              </div>
              ${BOREAS_PHASES.map((ph, idx) => {
                const phList = phaseSteps(ph);
                const phDone = phList.filter(s => stepChecks.has(String(s.num))).length;
                const allDone = phList.length > 0 && phDone === phList.length;
                const isAct = !q && idx === activePhaseIdx;
                return `
                  <button class="ti-step-row ${isAct ? "is-active" : ""} ${allDone ? "is-done" : ""}" data-ice-phase="${idx}" type="button">
                    <span class="ti-toc-num" style="width:26px;height:26px;font-size:11px">${escapeHtml(ph.num)}</span>
                    <span style="flex:1;min-width:0">
                      <span style="display:block;font-size:12.5px;font-weight:700">${escapeHtml(_exPick(ph.title_es, ph.title_en))}</span>
                      <span style="display:block;font-size:11px;color:var(--ti-text-muted)">${isEn ? "Steps" : "Pasos"} ${escapeHtml(ph.range_lbl)} · ${phDone}/${phList.length}</span>
                    </span>
                  </button>
                `;
              }).join("")}
            </aside>

            <div class="ti-stepper-stage">
              <div class="ti-section-head">
                <div>
                  <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">
                    ${q ? (isEn ? `SEARCH RESULTS (${shownSteps.length})` : `RESULTADOS (${shownSteps.length})`) : `${isEn ? "PHASE" : "FASE"} ${curPhase.num} · ${isEn ? "STEPS" : "PASOS"} ${curPhase.range_lbl}`}
                  </div>
                  <h2 class="ti-section-title" style="margin-top:2px">
                    ${q ? (isEn ? "Matching Boreas Steps" : "Pasos coincidentes en Boreas") : escapeHtml(_exPick(curPhase.title_es, curPhase.title_en))}
                  </h2>
                </div>
                ${!q ? `<span class="ti-badge gold">${shownSteps.filter(s => stepChecks.has(String(s.num))).length} / ${shownSteps.length}</span>` : ""}
              </div>

              ${shownSteps.length ? shownSteps.map(st => {
                const sKey = String(st.num);
                const isDone = stepChecks.has(sKey);
                const stTitle = _exPick(st.title_es, st.title);
                const stText = _exPick(st.walkthrough_es, st.walkthrough_en) || st.text || "";
                return `
                  <div class="ti-subcard ${isDone ? "is-done" : ""}" style="border-color:${isDone ? "var(--ti-green)" : "var(--ti-border-strong)"}">
                    <div style="display:flex;align-items:center;gap:10px">
                      <button class="ti-step-check ${isDone ? "is-checked" : ""}" data-ice-step-chk="${escapeHtml(sKey)}" type="button" title="${isEn ? "Toggle step" : "Marcar paso"}">${isDone ? "✓" : ""}</button>
                      <span class="ti-toc-num">${escapeHtml(st.num)}</span>
                      <strong style="font-size:14.5px;color:var(--ti-text);flex:1">${escapeHtml(stTitle)}</strong>
                    </div>
                    ${stText ? `<div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.55;white-space:pre-line">${escapeHtml(stText)}</div>` : ""}
                    ${(st.bullets || []).length ? `<ul style="margin:2px 0 0 18px;font-size:12px;color:var(--ti-text-muted)">${st.bullets.map(b => `<li>${escapeHtml(b)}</li>`).join("")}</ul>` : ""}
                    ${(st.gallery || []).length ? `
                      <div class="ti-ref-grid">
                        ${st.gallery.map(im => _figureHtml(im.url, "Reference", _exPick(im.caption_es, im.caption) || stTitle, "Icebreaker Boreas")).join("")}
                      </div>
                    ` : ""}
                  </div>
                `;
              }).join("") : `<div style="padding:24px;text-align:center;color:var(--ti-text-muted)">${isEn ? "No matching steps found." : "No se encontraron pasos."}</div>`}

              ${!q ? `
                <div class="ti-stepper-nav-footer">
                  <button class="ti-btn-dark" id="ice-prev-phase" type="button" ${activePhaseIdx === 0 ? "disabled" : ""}>← ${isEn ? "Previous phase" : "Fase anterior"}</button>
                  <button class="ti-btn-gold" id="ice-next-phase" type="button" ${activePhaseIdx >= BOREAS_PHASES.length - 1 ? "disabled" : ""}>${isEn ? "Next phase" : "Fase siguiente"} →</button>
                </div>
              ` : ""}
            </div>
          </div>
        </div>
      `;
    } else if (activeTab === "combat") {
      body.innerHTML = `
        <div class="ti-view">
          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "COMBAT INTELLIGENCE" : "INTELIGENCIA DE COMBATE"}</div>
                <h2 class="ti-section-title">${isEn ? "Enemy encounters & squad scaling" : "Encuentros enemigos y escalado de grupo"}</h2>
              </div>
              <div style="display:flex;gap:6px" id="ice-party-btns">
                ${["solo", "duo", "trio"].map(pm => `
                  <button class="filter-pill ${partyMode === pm ? "active" : ""}" data-party="${pm}" type="button">${pm.charAt(0).toUpperCase() + pm.slice(1)}</button>
                `).join("")}
              </div>
            </div>
            <div style="overflow-x:auto">
              <table class="ti-scaling-table" id="ice-scaling-tbl">
                <thead>
                  <tr>
                    <th>${isEn ? "Encounter" : "Encuentro"}</th>
                    <th data-col="solo" class="${partyMode === "solo" ? "is-col-active" : ""}">Solo</th>
                    <th data-col="duo" class="${partyMode === "duo" ? "is-col-active" : ""}">Duo</th>
                    <th data-col="trio" class="${partyMode === "trio" ? "is-col-active" : ""}">Trio</th>
                  </tr>
                </thead>
                <tbody>
                  ${(data.party_scaling || []).map(r => `
                    <tr>
                      <td>
                        <strong style="color:var(--ti-text)">${escapeHtml(_exPick(r.metric_es, r.metric_en))}</strong>
                        <span class="ti-badge" style="margin-left:6px">${escapeHtml(r.tag || "")}</span>
                      </td>
                      <td data-col="solo" class="${partyMode === "solo" ? "is-col-active" : ""}">${escapeHtml(r.solo)}</td>
                      <td data-col="duo" class="${partyMode === "duo" ? "is-col-active" : ""}">${escapeHtml(r.duo)}</td>
                      <td data-col="trio" class="${partyMode === "trio" ? "is-col-active" : ""}">${escapeHtml(r.trio)}</td>
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>
          </div>

          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "BOSSES & FACTIONS" : "JEFES Y FACCIONES"}</div>
                <h2 class="ti-section-title">${isEn ? "Bosses & enemies" : "Bosses y enemigos"}</h2>
              </div>
              <button class="ti-btn-dark" id="ice-boss-intel-btn" type="button">${isEn ? "Boss intelligence ›" : "Ver Bosses ›"}</button>
            </div>
            <div class="ti-grid-3">
              ${(bossesExt.boss_cards || []).map(bc => `
                <div class="ti-item-chip" style="align-items:flex-start">
                  <img class="ti-item-chip-ico" src="${escapeHtml(bc.avatar_url)}" alt="${escapeHtml(bc.name)}" style="object-fit:cover" />
                  <div style="flex:1;min-width:0">
                    <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                      <strong style="font-size:14px;color:var(--ti-text)">${escapeHtml(bc.name)}</strong>
                      <span class="ti-badge">${escapeHtml(bc.badge || "")}</span>
                    </div>
                    <div style="font-size:12px;color:var(--ti-text-muted);margin-top:4px;line-height:1.4">${escapeHtml(_exPick(bc.detail_es, bc.detail_en))}</div>
                  </div>
                </div>
              `).join("")}
            </div>
          </div>

          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "STERN HELIPAD EXTRACT" : "EXTRACCIÓN EN HELIPUERTO"}</div>
                <h2 class="ti-section-title">${isEn ? "Helicopter extraction" : "Extracción en Helicóptero"}</h2>
              </div>
              <span class="ti-badge gold">RSP-30 Green · €3,000</span>
            </div>
            <div class="ti-grid-2">
              <div class="ti-callout gold">
                <div><span class="ti-callout-title">${escapeHtml(_exPick(bossesExt.heli_fare_es, bossesExt.heli_fare_en))}</span></div>
              </div>
              <div class="ti-callout warn">
                <div>${escapeHtml(_exPick(bossesExt.no_insurance_es, bossesExt.no_insurance_en))}</div>
              </div>
            </div>
            <div class="ti-ref-grid is-wide-3">
              ${(bossesExt.zones || []).map(z => _figureHtml(z.image_url, _exPick(z.title_es, z.title_en), _exPick(z.detail_es, z.detail_en), "Icebreaker")).join("")}
            </div>
          </div>
        </div>
      `;
    } else {
      body.innerHTML = `
        <div class="ti-view">
          <div class="ti-card">
            <div class="ti-eyebrow">${isEn ? "SHIP KEYCARDS & STORY EQUIPMENT" : "TARJETAS Y EQUIPAMIENTO DE HISTORIA"}</div>
            <h2 class="ti-section-title">${isEn ? "Keys, loot & story equipment" : "Llaves, tarjetas y objetos del buque"}</h2>
            <div class="ti-grid-2">
              ${(data.keycards || []).map(k => `
                <div class="ti-subcard">
                  <div style="display:flex;align-items:center;gap:12px">
                    <img class="ti-item-chip-ico" src="${escapeHtml(k.icon_url)}" alt="${escapeHtml(k.name)}" />
                    <div style="min-width:0">
                      <strong style="font-size:14.5px;color:var(--ti-text)">${escapeHtml(k.name)}</strong>
                      <div style="font-size:12px;color:var(--ti-gold);margin-top:2px">${escapeHtml(_exPick(k.unlocks_es, k.unlocks_en))}</div>
                      <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(_exPick(k.spawn_note_es, k.spawn_note_en))}</div>
                    </div>
                  </div>
                  ${(k.images || []).length ? `
                    <div style="display:grid;grid-template-columns:repeat(${k.images.length},minmax(0,1fr));gap:6px">
                      ${k.images.map((imgU, i) => `
                        <img src="${escapeHtml(imgU)}" alt="${escapeHtml(k.name)}" data-zoom-src="${escapeHtml(imgU)}" data-zoom-title="${escapeHtml(k.name)} #${i + 1}" style="width:100%;height:102px;object-fit:cover;border-radius:6px;border:1px solid var(--ti-border);cursor:zoom-in" loading="lazy" />
                      `).join("")}
                    </div>
                  ` : ""}
                </div>
              `).join("")}
            </div>
          </div>

          ${engineSpawns.length ? `
            <div class="ti-card">
              <div class="ti-section-head">
                <div>
                  <div class="ti-eyebrow">${isEn ? "DEAD ENGINEER LOCATIONS" : "UBICACIONES EN EL INGENIERO"}</div>
                  <h2 class="ti-section-title">${isEn ? "Engine room keycard spawns" : "Spawns de tarjeta Engine Room"}</h2>
                </div>
                <span class="ti-badge">${engineSpawns.length} references</span>
              </div>
              <div class="ti-ref-grid">
                ${engineSpawns.map(sp => _figureHtml(sp.url, isEn ? "What to look for" : "Qué buscar", _exPick(sp.caption_es, sp.caption_en), "Engine room keycard")).join("")}
              </div>
            </div>
          ` : ""}

          ${(audioTape.items || []).length ? `
            <div class="ti-card">
              <div class="ti-eyebrow">${isEn ? "SCIENTIST EVIDENCE" : "EVIDENCIA DEL CIENTÍFICO"}</div>
              <h2 class="ti-section-title">${escapeHtml(audioTape.title || "Boreas scientist audio tape")}</h2>
              <div class="ti-grid-2">
                ${audioTape.items.map(it => `
                  <div class="ti-item-chip">
                    <img class="ti-item-chip-ico" src="${escapeHtml(it.icon_url)}" alt="${escapeHtml(it.name)}" />
                    <div>
                      <strong style="font-size:13.5px;color:var(--ti-text)">${escapeHtml(it.name)}</strong>
                      <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(_exPick(it.note_es, it.note_en))}</div>
                    </div>
                  </div>
                `).join("")}
              </div>
              <div class="ti-callout gold"><div>${escapeHtml(_exPick(audioTape.warning_es, audioTape.warning_en))}</div></div>
              <div class="ti-grid-2">
                ${audioTape.spawn_img ? _figureHtml(audioTape.spawn_img, isEn ? "What to look for" : "Ubicación", "Boreas scientist audio tape spawn", "Boreas") : ""}
                ${audioTape.intercom_img ? _figureHtml(audioTape.intercom_img, isEn ? "Map reference" : "Mapa", "Scientist Intercom location on map", "Boreas") : ""}
              </div>
            </div>
          ` : ""}
        </div>
      `;
    }

    _bindZoomFigures(container);
    container.querySelector("#ice-back-story")?.addEventListener("click", () => window.switchTab?.("story_quests"));
    container.querySelector("#ice-open-boreas-story")?.addEventListener("click", () => window.switchTab?.("story_quests"));
    container.querySelector("#ice-open-term-btn")?.addEventListener("click", () => window.switchTab?.("terminal"));
    container.querySelector("#ice-boss-intel-btn")?.addEventListener("click", () => window.switchTab?.("bosses"));
    ["1", "2", "3"].forEach(n => container.querySelector(`#ice-go-bosses-${n}`)?.addEventListener("click", () => window.switchTab?.("bosses")));
    const openBoreasMap = () => window.openImageLightbox?.(meta.map_full_url || meta.map_thumb_url, "Icebreaker (Boreas) Map", "50 min · 1–3 players");
    container.querySelector("#ice-open-map-btn")?.addEventListener("click", openBoreasMap);
    container.querySelector("#ice-walk-map-btn")?.addEventListener("click", openBoreasMap);

    container.querySelectorAll("[data-ice-tab]").forEach(btn => btn.addEventListener("click", () => {
      activeTab = btn.dataset.iceTab;
      render();
    }));

    container.querySelectorAll("[data-ice-prep]").forEach(btn => btn.addEventListener("click", () => {
      const k = btn.dataset.icePrep;
      if (prepChecks.has(k)) prepChecks.delete(k);
      else prepChecks.add(k);
      _lsSaveSet("ttc_ice_prep_checks", prepChecks);
      render();
    }));
    container.querySelector("#ice-reset-prep")?.addEventListener("click", () => {
      prepChecks.clear();
      _lsSaveSet("ttc_ice_prep_checks", prepChecks);
      render();
    });

    container.querySelectorAll("[data-ice-phase]").forEach(btn => btn.addEventListener("click", () => {
      stepSearch = "";
      activePhaseIdx = Number(btn.dataset.icePhase);
      render();
    }));
    container.querySelectorAll("[data-ice-step-chk]").forEach(btn => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const k = btn.dataset.iceStepChk;
      if (stepChecks.has(k)) stepChecks.delete(k);
      else stepChecks.add(k);
      _lsSaveSet("ttc_ice_step_checks", stepChecks);
      render();
    }));
    container.querySelector("#ice-reset-steps")?.addEventListener("click", () => {
      stepChecks.clear();
      _lsSaveSet("ttc_ice_step_checks", stepChecks);
      render();
    });
    container.querySelector("#ice-prev-phase")?.addEventListener("click", () => {
      if (activePhaseIdx > 0) { activePhaseIdx -= 1; render(); }
    });
    container.querySelector("#ice-next-phase")?.addEventListener("click", () => {
      if (activePhaseIdx < BOREAS_PHASES.length - 1) { activePhaseIdx += 1; render(); }
    });
    const stepSearchEl = container.querySelector("#ice-step-search");
    stepSearchEl?.addEventListener("input", (e) => {
      stepSearch = e.target.value;
      render();
      const again = container.querySelector("#ice-step-search");
      if (again) { again.focus(); again.setSelectionRange(stepSearch.length, stepSearch.length); }
    });

    container.querySelectorAll("#ice-party-btns .filter-pill, #ice-scaling-tbl th[data-col]").forEach(el => {
      el.addEventListener("click", () => {
        partyMode = el.dataset.party || el.dataset.col || "solo";
        render();
      });
    });
  }

  render();
};

/* ==================== TERMINAL (4 SUBMENÚS + STEPPER 01-12 + FINAL ACTIVO) ==================== */
window.TTCViews.renderTerminalView = async function (container) {
  const data = await window.pywebview.api.get_terminal_data();
  const meta = data.meta || {};
  const mode = String(meta.game_mode || "pvp").toUpperCase();
  const endingsObj = data.endings || {};
  const endingKeys = ["savior", "survivor", "debtor", "fallen"].filter(k => endingsObj[k]);
  const stages = data.walkthrough_stages || [];

  const savedEnding = _lsGetStr("ttc_term_active_ending", endingKeys[0] || "savior");
  let activeEnding = endingKeys.includes(savedEnding) ? savedEnding : (endingKeys[0] || "savior");
  let selectedEndingTab = activeEnding;
  let activeTab = "prep"; // "prep" | "endings" | "walkthrough" | "intel"
  let activeStageIdx = 0;
  let showAllPanels = false;
  let openEndingAccordions = new Set(["0"]);
  let doneSet = new Set(data.endings_done || []);
  let prepChecks = _lsGetSet("ttc_term_prep_checks");
  let stageChecks = _lsGetSet("ttc_term_stage_checks");

  function render() {
    const isEn = _exIsEn();
    const goalEnd = endingsObj[activeEnding] || endingsObj[endingKeys[0]] || {};
    const prepItems = [
      {
        id: "entry_item",
        name: goalEnd.entry_item_name || "Entry Keycard / Letter",
        icon_url: goalEnd.entry_item_icon || "/cache/gear/craft_rfid.png",
        note: isEn ? `Required for ${goalEnd.title || activeEnding} at Shoreline watchtower (21:00–06:00).` : `Obligatorio para ${goalEnd.title || activeEnding} en la torre de Shoreline (21:00–06:00).`,
        badge: goalEnd.title || activeEnding,
      },
      ...(data.warnings?.loadout_items || []).map((it, idx) => {
        const isAlpha = String(it.name || "").toLowerCase().includes("alpha-1");
        return {
          id: `load_${idx}`,
          name: it.name,
          icon_url: it.icon_url,
          note: _exPick(it.note_es, it.note_en),
          badge: isAlpha
            ? (activeEnding === "savior" ? (isEn ? "REQUIRED · SAVIOUR" : "OBLIGATORIO · SAVIOUR") : (isEn ? "Skip (Saviour only)" : "Omitir (solo Saviour)"))
            : "",
          dim: isAlpha && activeEnding !== "savior",
        };
      }),
    ];
    const prepDone = prepItems.filter(it => prepChecks.has(it.id)).length;
    const stagesDone = stages.filter(s => stageChecks.has(String(s.num))).length;
    const clk = window.computeTarkovRaidClock ? window.computeTarkovRaidClock(Date.now()) : null;

    const tabs = [
      { id: "prep", label: isEn ? `📋 Prep & Access (${prepDone}/${prepItems.length})` : `📋 Preparación & Acceso (${prepDone}/${prepItems.length})` },
      { id: "endings", label: isEn ? `🎭 4 Endings (${doneSet.size}/${data.endings_total || 4})` : `🎭 Los 4 Finales (${doneSet.size}/${data.endings_total || 4})` },
      { id: "walkthrough", label: isEn ? `🧭 Step-by-Step 01–12 (${stagesDone}/${stages.length})` : `🧭 Guía 01–12 (${stagesDone}/${stages.length})` },
      { id: "intel", label: isEn ? "🔑 Keys, Enemies & Flowchart" : "🔑 Llaves, Enemigos & Flowchart" },
    ];

    container.innerHTML = `
      <div class="ti-view">
        <div class="ti-top-crumb-bar">
          <button class="ti-crumb-pill gold" id="term-back-story" type="button">← ${isEn ? "Back to Main Story" : "Volver a Historia Principal"}</button>
          <span class="ti-crumb-pill" style="cursor:default">The Ticket · ${escapeHtml(mode)}</span>
          <button class="ti-crumb-pill" id="term-goal-pill" type="button" style="border-color:${escapeHtml(goalEnd.color || "var(--ti-gold)")}">
            🎯 ${isEn ? "Target ending:" : "Final objetivo:"} <strong style="color:${escapeHtml(goalEnd.color || "var(--ti-gold)")}">${escapeHtml(goalEnd.title || activeEnding)}</strong>
          </button>
          <span class="ti-crumb-pill" style="cursor:default">${isEn ? "Endings:" : "Finales:"} <strong style="color:var(--ti-gold);margin-left:4px">${doneSet.size} / ${data.endings_total || 4}</strong></span>
        </div>

        <div class="ti-editorial-hero is-compact">
          <img class="ti-editorial-hero-bg" src="${escapeHtml(meta.banner_url || "")}" alt="" />
          <div class="ti-editorial-hero-scrim"></div>
          <div class="ti-editorial-hero-inner">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
              <div>
                <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">${escapeHtml(meta.eyebrow || "FINAL RAID")} / ${escapeHtml(mode)}</div>
                <h1 class="ti-page-title" style="margin:2px 0 0 0">${escapeHtml(meta.title || "Terminal")}</h1>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="ti-btn-dark" id="term-open-ice-btn" type="button">Icebreaker ›</button>
                <button class="ti-btn-gold" id="term-open-entry-map" type="button">${isEn ? "Shoreline Watchtower Map" : "Mapa Torre Shoreline"} ⤢</button>
              </div>
            </div>
            <p class="ti-page-sub" style="max-width:780px;margin:0;font-size:13px">${escapeHtml(_exPick(meta.subtitle_es, meta.subtitle_en))}</p>
            <div class="ti-hero-stats-grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
              ${(meta.hero_stats || []).map(st => `
                <div class="ti-stat-chip">
                  <span class="ti-stat-chip-lbl">${escapeHtml(_exPick(st.label_es, st.label_en))}</span>
                  <span class="ti-stat-chip-val">${escapeHtml(_exPick(st.value_es, st.value_en))}</span>
                </div>
              `).join("")}
            </div>
          </div>
        </div>

        <nav class="ti-ex-subnav" aria-label="Terminal sections">
          <div class="ti-ex-subtabs-row">
            ${tabs.map(t => `
              <button class="ti-ex-subtab ${activeTab === t.id ? "active" : ""}" data-term-tab="${t.id}" type="button">${escapeHtml(t.label)}</button>
            `).join("")}
          </div>
          ${clk ? `
            <span class="ti-badge ${clk.terminalWindowActive ? "green" : ""}" style="font-size:11.5px">
              ${clk.terminalWindowActive
                ? (isEn ? "🟢 Port 21:00–06:00 OPEN" : "🟢 Ventana 21:00–06:00 ACTIVA")
                : (isEn ? `🕒 Port 21:00–06:00 (${clk.leftShort} / ${clk.rightShort})` : `🕒 Ventana 21:00–06:00 (${clk.leftShort} / ${clk.rightShort})`)}
            </span>
          ` : ""}
        </nav>

        <div id="term-subview-body"></div>
      </div>
    `;

    const body = container.querySelector("#term-subview-body");

    if (activeTab === "prep") {
      body.innerHTML = `
        <div class="ti-view">
          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "TARGET ROUTE & ENTRY WINDOW" : "RUTA OBJETIVO Y HORARIO DE ENTRADA"}</div>
                <h2 class="ti-section-title">${isEn ? "Choose your target ending" : "Elegí tu final objetivo"}</h2>
              </div>
              <div style="display:flex;gap:6px;flex-wrap:wrap">
                ${endingKeys.map(k => {
                  const e = endingsObj[k];
                  const isGoal = k === activeEnding;
                  return `
                    <button class="filter-pill ${isGoal ? "active" : ""}" data-set-goal="${escapeHtml(k)}" type="button" style="${isGoal ? `border-color:${escapeHtml(e.color)};color:${escapeHtml(e.color)}` : ""}">
                      ${doneSet.has(k) ? "✓ " : ""}${escapeHtml(e.title)}
                    </button>
                  `;
                }).join("")}
              </div>
            </div>
            <p class="ti-section-sub">${escapeHtml(_exPick(meta.access_window_es, meta.access_window_en))}</p>

            <div class="ti-section-head" style="margin-top:4px">
              <strong style="font-size:14.5px;color:var(--ti-text)">${isEn ? "Pre-raid loadout checklist" : "Checklist antes de entrar"} (${prepDone}/${prepItems.length})</strong>
              <button class="ti-btn-dark" id="term-reset-prep" type="button" style="height:28px;font-size:11.5px">${isEn ? "Reset checklist" : "Reiniciar"}</button>
            </div>
            <div class="ti-grid-2">
              ${prepItems.map(it => {
                const chk = prepChecks.has(it.id);
                return `
                  <button class="ti-check-item ${chk ? "is-checked" : ""}" data-term-prep="${escapeHtml(it.id)}" type="button" style="${it.dim ? "opacity:0.62" : ""}">
                    <span class="ti-check-box">${chk ? "✓" : ""}</span>
                    <img class="ti-item-chip-ico" src="${escapeHtml(it.icon_url)}" alt="${escapeHtml(it.name)}" />
                    <div style="flex:1;min-width:0">
                      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
                        <strong style="font-size:13.5px;color:var(--ti-text)">${escapeHtml(it.name)}</strong>
                        ${it.badge ? `<span class="ti-badge ${it.dim ? "" : "gold"}">${escapeHtml(it.badge)}</span>` : ""}
                      </div>
                      <div style="font-size:12px;color:var(--ti-text-muted);margin-top:2px">${escapeHtml(it.note)}</div>
                    </div>
                  </button>
                `;
              }).join("")}
            </div>

            <div class="ti-callout gold">
              <div>${escapeHtml(_exPick(data.warnings?.solo_note_es, data.warnings?.solo_note_en))}</div>
            </div>
            <div class="ti-callout warn">
              <div>
                <span class="ti-callout-title">${escapeHtml(_exPick(data.warnings?.sz1_title_es, data.warnings?.sz1_title_en))}</span>
                ${escapeHtml(_exPick(data.warnings?.sz1_detail_es, data.warnings?.sz1_detail_en))}
              </div>
            </div>
          </div>

          <div class="ti-card">
            <div class="ti-eyebrow">${isEn ? "EXTRACTION CAPACITY" : "CAPACIDAD DE EXTRACCIÓN"}</div>
            <h2 class="ti-section-title">${isEn ? "Zubr Boat seat table" : "Tabla de asientos del Barco Zubr"}</h2>
            <div style="overflow-x:auto">
              <table class="ti-scaling-table">
                <thead>
                  <tr>
                    <th>${isEn ? "Entrants" : "Entrantes"}</th>
                    <th>${isEn ? "Boat seats" : "Asientos Zubr"}</th>
                    <th>${isEn ? "Notes" : "Notas"}</th>
                  </tr>
                </thead>
                <tbody>
                  ${(data.zubr_table || []).map(row => `
                    <tr>
                      <td style="font-weight:700;color:var(--ti-text)">${escapeHtml(row.entrants)}</td>
                      <td><span class="ti-badge gold">${escapeHtml(row.seats)}</span></td>
                      <td style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(_exPick(row.notes_es, row.notes_en))}</td>
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      `;
    } else if (activeTab === "endings") {
      const e = endingsObj[selectedEndingTab] || endingsObj[endingKeys[0]] || {};
      const isGoal = selectedEndingTab === activeEnding;
      const isAch = doneSet.has(selectedEndingTab);
      const achObj = (data.ending_achievements || []).find(a => a.ending_id === selectedEndingTab);
      const endSteps = e.steps || [];

      body.innerHTML = `
        <div class="ti-view">
          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "SELECT AN ENDING TO INSPECT" : "SELECCIONÁ UN FINAL"}</div>
                <h2 class="ti-section-title">${isEn ? "The 4 Story Endings" : "Los 4 Finales de la Historia"}</h2>
              </div>
              <span class="ti-badge gold">${doneSet.size} / ${data.endings_total || 4} ${isEn ? "achieved" : "completados"}</span>
            </div>

            <div style="display:flex;gap:8px;flex-wrap:wrap">
              ${endingKeys.map(k => {
                const item = endingsObj[k];
                const isSel = k === selectedEndingTab;
                const isDone = doneSet.has(k);
                return `
                  <button class="ti-ex-subtab ${isSel ? "active" : ""}" data-select-ending="${escapeHtml(k)}" type="button" style="border-top:3px solid ${escapeHtml(item.color || "var(--ti-gold)")}">
                    <span style="color:${escapeHtml(item.color || "var(--ti-text)")}">${isDone ? "✓ " : ""}${escapeHtml(item.title)}</span>
                    ${k === activeEnding ? `<span class="ti-badge gold" style="font-size:10px">${isEn ? "TARGET" : "OBJETIVO"}</span>` : ""}
                  </button>
                `;
              }).join("")}
            </div>
          </div>

          <div class="ti-card" style="border-top:3px solid ${escapeHtml(e.color || "var(--ti-gold)")}">
            <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:14px;flex-wrap:wrap">
              <div style="display:flex;align-items:center;gap:14px;flex:1;min-width:240px">
                ${achObj ? window.TI.achBadgeHtml(achObj) : ""}
                <div>
                  <div class="ti-eyebrow" style="color:${escapeHtml(e.color || "var(--ti-gold)")};margin:0">${escapeHtml(_exPick(e.badge_es, e.badge_en))}</div>
                  <h2 style="margin:2px 0;font-size:24px;color:${escapeHtml(e.color || "var(--ti-text)")}">${escapeHtml(e.title || "")}</h2>
                  ${achObj ? `<div style="font-size:12px;color:var(--ti-text-muted)">🏆 ${escapeHtml(achObj.name)} — ${escapeHtml(achObj.description || "")}</div>` : ""}
                </div>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="filter-pill ${isGoal ? "active" : ""}" data-set-goal="${escapeHtml(selectedEndingTab)}" type="button">
                  ${isGoal ? (isEn ? "🎯 Active target" : "🎯 Objetivo activo") : (isEn ? "Set as target route" : "Usar como objetivo")}
                </button>
                <button class="filter-pill ${isAch ? "active" : ""}" data-toggle-ending="${escapeHtml(selectedEndingTab)}" type="button">
                  ${isAch ? (isEn ? "✓ Achieved" : "✓ Final completado") : (isEn ? "Mark achieved" : "Marcar completado")}
                </button>
              </div>
            </div>

            <div class="ti-detail-2">
              <div class="ti-item-chip" style="border-color:rgba(215,185,129,0.4)">
                <img class="ti-item-chip-ico" src="${escapeHtml(e.entry_item_icon || "/cache/gear/craft_rfid.png")}" alt="" />
                <div>
                  <div style="font-size:10.5px;color:var(--ti-text-muted);text-transform:uppercase">Entry Item (21:00–06:00)</div>
                  <strong style="font-size:14px;color:var(--ti-text)">${escapeHtml(e.entry_item_name || "")}</strong>
                </div>
              </div>
              <div class="ti-subcard">
                <div class="ti-eyebrow" style="margin:0">${isEn ? "ROUTE SEQUENCE" : "SECUENCIA DE RUTA"}</div>
                <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.45">${escapeHtml(_exPick(e.route_es, e.route_en))}</div>
              </div>
            </div>

            <p style="margin:0;font-size:13px;color:var(--ti-text-soft);line-height:1.5">${escapeHtml(_exPick(e.req_es, e.req_en))}</p>

            ${selectedEndingTab === "savior" ? `
              <div class="ti-callout warn">
                <div>${escapeHtml(_exPick(data.warnings?.savior_banner_es, data.warnings?.savior_banner_en))}</div>
              </div>
            ` : ""}

            <div class="ti-section-head" style="margin-top:4px">
              <strong style="font-size:15px;color:var(--ti-text)">${isEn ? `The Ticket steps for ${e.title} (${endSteps.length})` : `Pasos previos en The Ticket para ${e.title} (${endSteps.length})`}</strong>
              <div style="display:flex;gap:6px">
                <button class="ti-btn-dark" id="term-expand-acc" type="button" style="height:28px;font-size:11.5px">${isEn ? "Expand all" : "Expandir todos"}</button>
                <button class="ti-btn-dark" id="term-collapse-acc" type="button" style="height:28px;font-size:11.5px">${isEn ? "Collapse all" : "Cerrar todos"}</button>
              </div>
            </div>

            <div style="display:flex;flex-direction:column;gap:8px">
              ${endSteps.map((st, idx) => {
                const isOpen = openEndingAccordions.has(String(idx));
                const stTitle = _exPick(st.title_es, st.title) || st.raw_title || "";
                const stBody = _exPick(st.walkthrough_es, st.walkthrough_en) || st.text || "";
                return `
                  <div class="ti-accordion-item">
                    <button class="ti-accordion-head" data-acc-idx="${idx}" type="button">
                      <span style="display:flex;align-items:center;gap:10px;min-width:0">
                        <span class="ti-toc-num" style="width:26px;height:26px;font-size:11px">${idx + 1}</span>
                        <strong style="font-size:13.5px;color:var(--ti-text)">${escapeHtml(stTitle)}</strong>
                      </span>
                      <span style="color:var(--ti-gold);font-size:13px">${isOpen ? "▾" : "▸"}</span>
                    </button>
                    ${isOpen ? `
                      <div class="ti-accordion-body">
                        ${stBody ? `<div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.55;white-space:pre-line">${escapeHtml(stBody)}</div>` : ""}
                        ${(st.gallery || []).length ? `
                          <div class="ti-ref-grid">
                            ${st.gallery.map(im => _figureHtml(im.url, isEn ? "Reference" : "Referencia", _exPick(im.caption_es, im.caption) || stTitle, e.title)).join("")}
                          </div>
                        ` : ""}
                      </div>
                    ` : ""}
                  </div>
                `;
              }).join("")}
            </div>
          </div>
        </div>
      `;
    } else if (activeTab === "walkthrough") {
      if (activeStageIdx >= stages.length) activeStageIdx = 0;
      const st = stages[activeStageIdx] || stages[0] || {};
      const stNum = String(st.num || "01");
      const stDone = stageChecks.has(stNum);
      const isSaviorGoal = activeEnding === "savior";

      body.innerHTML = `
        <div class="ti-stepper-layout">
          <aside class="ti-stepper-rail">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding-bottom:6px;border-bottom:1px solid var(--ti-divider)">
              <div>
                <div class="ti-eyebrow" style="margin:0">${isEn ? "TERMINAL STAGES" : "ETAPAS TERMINAL"}</div>
                <strong style="font-size:13.5px;color:var(--ti-text)">${stagesDone} / ${stages.length}</strong>
              </div>
              <button class="ti-btn-dark" id="term-reset-stages" type="button" style="height:26px;padding:0 8px;font-size:11px">${isEn ? "Reset" : "Reiniciar"}</button>
            </div>
            ${stages.map((s, idx) => {
              const k = String(s.num);
              const done = stageChecks.has(k);
              const isAct = idx === activeStageIdx;
              const dimSavior = s.savior_only && !isSaviorGoal;
              return `
                <div class="ti-step-row ${isAct ? "is-active" : ""} ${done ? "is-done" : ""} ${dimSavior ? "is-dim" : ""}" data-term-stage="${idx}" role="button" tabindex="0">
                  <button class="ti-step-check ${done ? "is-checked" : ""}" data-term-stage-chk="${escapeHtml(k)}" type="button">${done ? "✓" : ""}</button>
                  <span class="ti-toc-num" style="width:24px;height:24px;font-size:11px">${escapeHtml(s.num)}</span>
                  <span style="flex:1;min-width:0">
                    <span style="display:block;font-size:12px;font-weight:700;line-height:1.25">${escapeHtml(_exPick(s.title_es, s.title_en))}</span>
                    ${s.savior_only ? `<span style="display:block;font-size:10.5px;color:${isSaviorGoal ? "var(--ti-red)" : "var(--ti-text-muted)"};font-weight:700">${isSaviorGoal ? (isEn ? "REQUIRED · SAVIOUR" : "OBLIGATORIO · SAVIOUR") : "Saviour only"}</span>` : ""}
                  </span>
                </div>
              `;
            }).join("")}
          </aside>

          <div class="ti-stepper-stage">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
              <div style="display:flex;align-items:center;gap:10px">
                <span class="ti-toc-num">${escapeHtml(st.num)}</span>
                <div>
                  <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">${escapeHtml(st.location_tag || "Terminal")}</div>
                  <h2 style="margin:2px 0 0 0;font-size:20px;color:var(--ti-text)">${Number(st.num)}. ${escapeHtml(_exPick(st.title_es, st.title_en))}</h2>
                </div>
              </div>
              <div style="display:flex;gap:8px;align-items:center">
                ${st.savior_only ? `<span class="ti-badge" style="border-color:var(--ti-red);color:var(--ti-red)">${isSaviorGoal ? (isEn ? "REQUIRED FOR SAVIOUR" : "OBLIGATORIO SAVIOUR") : "Saviour only"}</span>` : ""}
                <button class="filter-pill ${stDone ? "active" : ""}" data-term-stage-chk="${escapeHtml(stNum)}" type="button">
                  ${stDone ? (isEn ? "✓ Completed" : "✓ Completada") : (isEn ? "Mark stage" : "Marcar etapa")}
                </button>
              </div>
            </div>

            <p style="margin:0;font-size:13.5px;color:var(--ti-text-soft);line-height:1.6">${escapeHtml(_exPick(st.summary_es, st.summary_en))}</p>

            ${st.callout ? `
              <div class="ti-callout ${escapeHtml(st.callout.tone || "gold")}">
                <div>
                  <span class="ti-callout-title">${escapeHtml(_exPick(st.callout.title_es, st.callout.title_en))}</span>
                  ${escapeHtml(_exPick(st.callout.body_es, st.callout.body_en))}
                </div>
              </div>
            ` : ""}

            ${(_exPick(st.bullets_es, st.bullets_en) || []).length ? `
              <ul style="margin:0 0 0 18px;font-size:12.5px;color:var(--ti-text-muted);line-height:1.55">
                ${(_exPick(st.bullets_es, st.bullets_en) || []).map(b => `<li>${escapeHtml(b)}</li>`).join("")}
              </ul>
            ` : ""}

            ${(st.maps || []).length ? `
              <div>
                <div class="ti-section-head" style="margin-bottom:6px">
                  <span style="font-size:12px;font-weight:700;color:var(--ti-gold)">${isEn ? "Marked maps" : "Mapas marcados"}</span>
                  <span class="ti-badge">${st.maps.length} ${st.maps.length === 1 ? "reference" : "references"}</span>
                </div>
                <div class="ti-ref-grid" style="grid-template-columns:repeat(${Math.min(2, st.maps.length)},minmax(0,1fr))">
                  ${st.maps.map(m => _figureHtml(m.url, isEn ? "Map reference" : "Mapa de referencia", _exPick(m.caption_es, m.caption_en), `Stage ${st.num}`)).join("")}
                </div>
              </div>
            ` : ""}

            ${(st.screenshots || []).length ? `
              <div>
                <div class="ti-section-head" style="margin-bottom:6px">
                  <span style="font-size:12px;font-weight:700;color:var(--ti-gold)">${isEn ? "Location screenshots" : "Capturas de ubicación"}</span>
                  <span class="ti-badge">${st.screenshots.length} ${st.screenshots.length === 1 ? "reference" : "references"}</span>
                </div>
                <div class="ti-ref-grid">
                  ${st.screenshots.map(sc => _figureHtml(sc.url, isEn ? "What to look for" : "Qué buscar", _exPick(sc.caption_es, sc.caption_en), `Stage ${st.num}`)).join("")}
                </div>
              </div>
            ` : ""}

            ${(st.extra_gallery || []).length ? `
              <div>
                <button class="ti-btn-dark" id="term-toggle-panels" type="button">
                  ${showAllPanels
                    ? (isEn ? "Hide electrical panels" : "Ocultar tableros eléctricos")
                    : (isEn ? `Show all ${st.extra_gallery.length} electrical panel photos` : `Ver los ${st.extra_gallery.length} tableros eléctricos`)}
                </button>
                ${showAllPanels ? `
                  <div class="ti-ref-grid" style="margin-top:10px">
                    ${st.extra_gallery.map(ep => _figureHtml(ep.url, "Panel", _exPick(ep.caption_es, ep.caption_en), `Stage ${st.num}`)).join("")}
                  </div>
                ` : ""}
              </div>
            ` : ""}

            <div class="ti-stepper-nav-footer">
              <button class="ti-btn-dark" id="term-prev-stage" type="button" ${activeStageIdx === 0 ? "disabled" : ""}>← ${isEn ? "Previous stage" : "Etapa anterior"}</button>
              <button class="ti-btn-gold" id="term-next-stage" type="button" ${activeStageIdx >= stages.length - 1 ? "disabled" : ""}>${isEn ? "Next stage" : "Siguiente etapa"} →</button>
            </div>
          </div>
        </div>
      `;
    } else {
      const stage12 = stages.find(s => String(s.num) === "12") || {};
      body.innerHTML = `
        <div class="ti-view">
          <div class="ti-card">
            <div class="ti-eyebrow">${isEn ? "KEYS & EQUIPMENT FOUND INSIDE TERMINAL" : "LLAVES Y CARGAS DENTRO DE TERMINAL"}</div>
            <h2 class="ti-section-title">${isEn ? "Keys found inside Terminal" : "Llaves en Terminal (Armory 100%)"}</h2>
            <div class="ti-grid-2">
              ${(data.keys || []).map(k => `
                <div class="ti-subcard">
                  <div style="display:flex;align-items:center;gap:10px">
                    <img class="ti-item-chip-ico" src="${escapeHtml(k.icon_url)}" alt="${escapeHtml(k.name)}" style="width:40px;height:40px" />
                    <div style="min-width:0">
                      <strong style="font-size:13.5px;color:var(--ti-text)">${escapeHtml(k.name)}</strong>
                      <div style="font-size:11.5px;color:var(--ti-green)">${escapeHtml(k.spawn_rate)}</div>
                    </div>
                  </div>
                  <div style="font-size:12.5px;color:var(--ti-text-muted)">${escapeHtml(_exPick(k.desc_es, k.desc_en))}</div>
                  ${(k.images || []).length ? `
                    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin-top:4px">
                      ${k.images.map((u, i) => `<img src="${escapeHtml(u)}" alt="${escapeHtml(k.name)}" data-zoom-src="${escapeHtml(u)}" data-zoom-title="${escapeHtml(k.name)} #${i + 1}" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:6px;border:1px solid var(--ti-border);cursor:zoom-in" loading="lazy" />`).join("")}
                    </div>
                  ` : ""}
                </div>
              `).join("")}
            </div>
          </div>

          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow">${isEn ? "HOSTILE FORCES & FLOWCHART" : "FACCIONES HOSTILES Y DIAGRAMA"}</div>
                <h2 class="ti-section-title">${isEn ? "Enemies inside Terminal" : "Facciones en Terminal & Flowchart"}</h2>
              </div>
              <button class="ti-btn-dark" id="term-go-bosses" type="button">${isEn ? "Boss intelligence ›" : "Ver Bosses ›"}</button>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <span class="ti-badge gold">Black Division (Armored Class 5/6)</span>
              <span class="ti-badge">Scavs &amp; classic bosses</span>
              <span class="ti-badge">RUAF Garrison (Allies inside Terminal)</span>
            </div>
            <div class="ti-ref-grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
              ${(stage12.maps || []).map(m => _figureHtml(m.url, isEn ? "Story Flowchart" : "Diagrama de Rutas", _exPick(m.caption_es, m.caption_en), "The Ticket")).join("")}
              ${(stage12.screenshots || []).map(sc => _figureHtml(sc.url, isEn ? "Reference" : "Referencia", _exPick(sc.caption_es, sc.caption_en), "The Ticket")).join("")}
            </div>
          </div>
        </div>
      `;
    }

    _bindZoomFigures(container);

    container.querySelector("#term-back-story")?.addEventListener("click", () => window.switchTab?.("story_quests"));
    container.querySelector("#term-open-ice-btn")?.addEventListener("click", () => window.switchTab?.("icebreaker"));
    container.querySelector("#term-go-bosses")?.addEventListener("click", () => window.switchTab?.("bosses"));
    container.querySelector("#term-goal-pill")?.addEventListener("click", () => {
      activeTab = "endings";
      selectedEndingTab = activeEnding;
      render();
    });
    container.querySelector("#term-open-entry-map")?.addEventListener("click", () => {
      window.openImageLightbox?.(meta.entry_map_url, "Shoreline Harbor Watchtower", "Terminal Entry (21:00–06:00)");
    });

    container.querySelectorAll("[data-term-tab]").forEach(btn => btn.addEventListener("click", () => {
      activeTab = btn.dataset.termTab;
      render();
    }));

    container.querySelectorAll("[data-set-goal]").forEach(btn => btn.addEventListener("click", () => {
      activeEnding = btn.dataset.setGoal;
      _lsSetStr("ttc_term_active_ending", activeEnding);
      render();
    }));

    container.querySelectorAll("[data-select-ending]").forEach(btn => btn.addEventListener("click", () => {
      selectedEndingTab = btn.dataset.selectEnding;
      openEndingAccordions = new Set(["0"]);
      render();
    }));

    container.querySelectorAll("[data-toggle-ending]").forEach(btn => btn.addEventListener("click", async (ev) => {
      ev.stopPropagation();
      const eid = btn.dataset.toggleEnding;
      const res = await window.pywebview.api.toggle_story_ending(eid);
      if (res?.ok) {
        doneSet = new Set(res.endings_done || []);
        render();
      }
    }));

    container.querySelectorAll("[data-term-prep]").forEach(btn => btn.addEventListener("click", () => {
      const k = btn.dataset.termPrep;
      if (prepChecks.has(k)) prepChecks.delete(k);
      else prepChecks.add(k);
      _lsSaveSet("ttc_term_prep_checks", prepChecks);
      render();
    }));
    container.querySelector("#term-reset-prep")?.addEventListener("click", () => {
      prepChecks.clear();
      _lsSaveSet("ttc_term_prep_checks", prepChecks);
      render();
    });

    container.querySelectorAll("[data-acc-idx]").forEach(btn => btn.addEventListener("click", () => {
      const idx = btn.dataset.accIdx;
      if (openEndingAccordions.has(idx)) openEndingAccordions.delete(idx);
      else openEndingAccordions.add(idx);
      render();
    }));
    container.querySelector("#term-expand-acc")?.addEventListener("click", () => {
      const stepsLen = (endingsObj[selectedEndingTab]?.steps || []).length;
      openEndingAccordions = new Set(Array.from({ length: stepsLen }, (_, i) => String(i)));
      render();
    });
    container.querySelector("#term-collapse-acc")?.addEventListener("click", () => {
      openEndingAccordions.clear();
      render();
    });

    container.querySelectorAll("[data-term-stage]").forEach(row => row.addEventListener("click", (e) => {
      if (e.target.closest("[data-term-stage-chk]")) return;
      activeStageIdx = Number(row.dataset.termStage);
      render();
    }));
    container.querySelectorAll("[data-term-stage-chk]").forEach(btn => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const k = btn.dataset.termStageChk;
      if (stageChecks.has(k)) stageChecks.delete(k);
      else stageChecks.add(k);
      _lsSaveSet("ttc_term_stage_checks", stageChecks);
      render();
    }));
    container.querySelector("#term-reset-stages")?.addEventListener("click", () => {
      stageChecks.clear();
      _lsSaveSet("ttc_term_stage_checks", stageChecks);
      render();
    });
    container.querySelector("#term-toggle-panels")?.addEventListener("click", () => {
      showAllPanels = !showAllPanels;
      render();
    });
    container.querySelector("#term-prev-stage")?.addEventListener("click", () => {
      if (activeStageIdx > 0) { activeStageIdx -= 1; render(); }
    });
    container.querySelector("#term-next-stage")?.addEventListener("click", () => {
      if (activeStageIdx < stages.length - 1) { activeStageIdx += 1; render(); }
    });
  }

  render();
};

/* ================= 3. END OF THE LINE (PATCH 1.4.0.0) ================= */
window.TTCViews.renderEndOfTheLineView = async function (container) {
  const data = await window.pywebview.api.get_end_of_the_line_data();
  const checked = _lsGetSet("ttc_eotl_guiding_hand_checks", []);
  let subTab = "overview"; // overview | questline | boss | extracts

  function render() {
    const isEn = _exIsEn();
    const meta = data.meta || {};
    const prereqs = data.prereqs || [];
    const questline = data.questline || [];
    const bunkerQuests = data.bunker_quests || [];
    const tunnelSpawns = data.tunnel_map_spawns || [];
    const extracts = data.extracts || [];
    const warnings = data.warnings || [];
    const boss = data.boss || null;

    const totalObjs = questline.reduce((acc, q) => acc + (q.objectives || []).length, 0);
    const doneObjs = questline.reduce((acc, q) => acc + (q.objectives || []).filter(o => checked.has(o.id)).length, 0);
    const pct = totalObjs ? Math.round((doneObjs / totalObjs) * 100) : 0;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M3 20h18"/><path d="M5 20V8l7-5 7 5v12"/><path d="M9 20v-7h6v7"/><circle cx="12" cy="10" r="1"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">${escapeHtml(meta.eyebrow || "PATCH 1.4.0.0")}</div>
            <h1 class="ti-page-title">${escapeHtml(meta.title || "End of the Line")}</h1>
            <p class="ti-page-sub">${escapeHtml(isEn ? meta.subtitle_en : meta.subtitle_es)}</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-kpi-box" style="min-width:170px">
            <div class="ti-kpi-lbl">The Guiding Hand</div>
            <div class="ti-kpi-num">${doneObjs} / ${totalObjs}</div>
            <div class="ti-kpi-sub">${pct}% ${isEn ? "unlocked" : "completado"}</div>
          </div>
        </div>
      </section>

      <div class="ti-panel" style="margin-bottom:16px">
        <div class="ti-seg-tabs">
          <button class="ti-seg-btn ${subTab === "overview" ? "active" : ""}" data-eotl-tab="overview" type="button">${isEn ? "Overview & Access" : "Resumen & Acceso"}</button>
          <button class="ti-seg-btn ${subTab === "questline" ? "active" : ""}" data-eotl-tab="questline" type="button">The Guiding Hand (${doneObjs}/${totalObjs})</button>
          <button class="ti-seg-btn ${subTab === "boss" ? "active" : ""}" data-eotl-tab="boss" type="button">Boss: Povodyr</button>
          <button class="ti-seg-btn ${subTab === "extracts" ? "active" : ""}" data-eotl-tab="extracts" type="button">${isEn ? "Extracts & Tunnel Map" : "Extracciones & Tunnel Map"}</button>
        </div>
      </div>

      ${subTab === "overview" ? `
        <div class="ti-grid-4" style="margin-bottom:16px">
          ${(meta.hero_stats || []).map(st => `
            <div class="ti-kpi-box">
              <div class="ti-kpi-lbl">${escapeHtml(isEn ? st.label_en : st.label_es)}</div>
              <div class="ti-kpi-num">${escapeHtml(isEn ? st.value_en : st.value_es)}</div>
            </div>
          `).join("")}
        </div>
        <div class="ti-grid-2" style="margin-bottom:16px">
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">${isEn ? "ACCESS REQUIREMENTS" : "REQUISITOS DE ACCESO"}</div>
            ${prereqs.map(p => `
              <div class="ti-subcard">
                <strong style="color:var(--ti-gold);font-size:13.5px">${escapeHtml(isEn ? p.title_en : p.title_es)}</strong>
                <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.5">${escapeHtml(isEn ? p.desc_en : p.desc_es)}</div>
              </div>
            `).join("")}
          </div>
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-red)">${isEn ? "TACTICAL WARNINGS" : "AVISOS TÁCTICOS"}</div>
            ${warnings.map(w => `
              <div class="ti-subcard" style="border-left:3px solid var(--ti-red)">
                <strong style="color:var(--ti-text);font-size:13.5px">${escapeHtml(isEn ? w.title_en : w.title_es)}</strong>
                <div style="font-size:12.5px;color:var(--ti-text-muted);line-height:1.5">${escapeHtml(isEn ? w.desc_en : w.desc_es)}</div>
              </div>
            `).join("")}
          </div>
        </div>
      ` : subTab === "questline" ? `
        <div class="ti-panel" style="margin-bottom:14px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
          <div style="font-size:13px;color:var(--ti-text-soft)">${isEn ? "Interactive Jaeger & Prapor quest chain checklist (saved locally)." : "Checklist interactiva de la cadena de Jaeger y Prapor (guardada en local)."}</div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button class="ti-btn-dark" id="eotl-open-quests" type="button">${isEn ? "Filter in Quests →" : "Filtrar en Quests →"}</button>
            <button class="ti-btn-dark" id="eotl-reset-checks" type="button">${isEn ? "Reset progress" : "Reiniciar progreso"}</button>
          </div>
        </div>
        <div style="display:flex;flex-direction:column;gap:12px;margin-bottom:16px">
          ${questline.map(q => {
            const qDone = (q.objectives || []).filter(o => checked.has(o.id)).length;
            const qTot = (q.objectives || []).length;
            return `
              <div class="ti-panel">
                <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
                  <div>
                    <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">PASO ${escapeHtml(q.step)} · ${escapeHtml(q.trader)} · ${escapeHtml(q.map)}</div>
                    <h3 style="margin:2px 0 0;font-size:16.5px;color:var(--ti-text)">${escapeHtml(q.name)}</h3>
                  </div>
                  <span class="ti-badge ${qDone === qTot && qTot ? "green" : "gold"}">${qDone}/${qTot}</span>
                </div>
                <div style="font-size:12.8px;color:var(--ti-text-muted);line-height:1.5">${escapeHtml(isEn ? q.summary_en : q.summary_es)}</div>
                <div style="display:flex;flex-direction:column;gap:6px">
                  ${(q.objectives || []).map(o => {
                    const isChk = checked.has(o.id);
                    return `
                      <button class="ti-check-item ${isChk ? "is-checked" : ""}" data-eotl-chk="${escapeHtml(o.id)}" type="button">
                        <span class="ti-check-box">${isChk ? "✓" : ""}</span>
                        <span style="font-size:13px;color:var(--ti-text-soft)">${escapeHtml(isEn ? o.en : o.es)}</span>
                      </button>
                    `;
                  }).join("")}
                </div>
              </div>
            `;
          }).join("")}
        </div>
        ${bunkerQuests.length ? `
          <div class="ti-panel">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:8px">
              <div>
                <div class="ti-eyebrow" style="margin:0;color:var(--ti-blue)">${isEn ? "POST-INVITATION BUNKER QUESTS" : "MISIONES DEL BÚNKER NODE-3 (POST-INVITATION)"}</div>
                <h3 style="margin:2px 0 0;font-size:16px;color:var(--ti-text)">${isEn ? "Synced with Quest Tracker" : "Sincronizadas con el Quest Tracker"}</h3>
              </div>
              <span class="ti-badge green">${bunkerQuests.filter(q => q.is_completed).length}/${bunkerQuests.length}</span>
            </div>
            <div class="ti-grid-2">
              ${bunkerQuests.map(q => `
                <div class="ti-subcard ${q.is_completed ? "is-done" : ""}" style="gap:6px">
                  <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px">
                    <div>
                      <div style="font-size:11px;color:var(--ti-gold);font-weight:700">${escapeHtml(q.trader)} · +${Number(q.exp || 0).toLocaleString("es-AR")} XP</div>
                      <strong style="font-size:14.5px;color:var(--ti-text)">${escapeHtml(q.title)}</strong>
                    </div>
                    <button class="ti-check-btn ${q.is_completed ? "checked" : ""}" data-eotl-qid="${q.quest_id}" type="button" title="${q.is_completed ? "Completada" : "Marcar completada"}">${window.TI.check}</button>
                  </div>
                  <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.45">${escapeHtml(isEn ? q.summary_en : q.summary_es)}</div>
                  <div style="font-size:11.5px;color:var(--ti-green)">${escapeHtml(isEn ? q.reward_en : q.reward_es)}</div>
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}
      ` : subTab === "boss" && boss ? `
        <div class="ti-grid-2" style="margin-bottom:16px">
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">${escapeHtml(boss.name)} (${escapeHtml(boss.russian_name || "")})</div>
            <div class="ti-grid-3" style="margin-top:6px">
              <div class="ti-kpi-box"><div class="ti-kpi-lbl">Total HP</div><div class="ti-kpi-num">${boss.total_hp}</div></div>
              <div class="ti-kpi-box"><div class="ti-kpi-lbl">Head HP</div><div class="ti-kpi-num red">${boss.hp_breakdown?.Head || 120}</div></div>
              <div class="ti-kpi-box"><div class="ti-kpi-lbl">Spawn</div><div class="ti-kpi-num green">${escapeHtml(boss.pvp_chance || "100%")}</div></div>
            </div>
            <div style="font-size:12.5px;color:var(--ti-text-muted);margin-top:4px">
              ${Object.entries(boss.hp_breakdown || {}).map(([k, v]) => `<span class="ti-badge" style="margin-right:4px">${escapeHtml(k)}: ${v}</span>`).join("")}
            </div>
            <div class="ti-subcard">
              <strong style="color:var(--ti-blue);font-size:13px">${escapeHtml(boss.followers?.name || "Seguidores")}</strong>
              <div style="font-size:12.5px;color:var(--ti-text-soft)">${escapeHtml(boss.followers?.gear || "")}</div>
              <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(boss.followers?.behavior || "")}</div>
            </div>
          </div>
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-green)">${isEn ? "TACTICS & LOOT" : "TÁCTICAS Y BOTÍN"}</div>
            <ul style="margin:0 0 0 18px;font-size:12.8px;color:var(--ti-text-soft);line-height:1.6">
              ${(boss.tactics || []).map(t => `<li>${escapeHtml(t)}</li>`).join("")}
            </ul>
            <div class="ti-subcard">
              <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">ARMAS & LOOT DESTACADO</div>
              <div style="font-size:12.5px;color:var(--ti-text-soft);line-height:1.55">
                ${[...(boss.weapons || []), ...(boss.notable_loot || [])].map(x => `• ${escapeHtml(x)}`).join("<br/>")}
              </div>
            </div>
          </div>
        </div>
      ` : `
        <div class="ti-grid-3" style="margin-bottom:16px">
          ${extracts.map(ex => `
            <div class="ti-panel">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:8px">
                <strong style="color:var(--ti-gold);font-size:15.5px">${escapeHtml(ex.name)}</strong>
                <span class="ti-badge blue">${escapeHtml(ex.type)}</span>
              </div>
              <div style="font-size:13px;color:var(--ti-text-soft);line-height:1.55">${escapeHtml(isEn ? ex.req_en : ex.req_es)}</div>
            </div>
          `).join("")}
        </div>
        ${tunnelSpawns.length ? `
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">${isEn ? "TUNNEL MAP SPAWNS (DIRECT QUEUE & 3× FOR STRATEGIC RESERVE)" : "SPAWNS DE TUNNEL MAP (COLA DIRECTA Y 3× PARA STRATEGIC RESERVE)"}</div>
            <div style="font-size:12.5px;color:var(--ti-text-muted);margin:4px 0 8px">${isEn ? "2 Woods transits (Bunker + Mountain near Sniper Rock) unlock after 'In Beast's Skin'. Direct queue consumes 1 Tunnel map per squad member." : "Existen 2 tránsitos en Woods (Búnker + Montaña en Sniper Rock) tras 'In Beast's Skin'. La cola directa consume 1 Tunnel map por jugador."}</div>
            <div class="ti-grid-2">
              ${tunnelSpawns.map(sp => `
                <div class="ti-subcard">
                  <strong style="color:var(--ti-text);font-size:13.5px">${escapeHtml(isEn ? sp.loc_en : sp.loc_es)}</strong>
                  <div style="font-size:12.5px;color:var(--ti-text-soft)">${escapeHtml(isEn ? sp.detail_en : sp.detail_es)}</div>
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}
      `}
    `;

    container.querySelectorAll("[data-eotl-tab]").forEach(btn => btn.addEventListener("click", () => {
      subTab = btn.dataset.eotlTab;
      render();
    }));
    container.querySelectorAll("[data-eotl-chk]").forEach(btn => btn.addEventListener("click", () => {
      const id = btn.dataset.eotlChk;
      if (checked.has(id)) checked.delete(id);
      else checked.add(id);
      _lsSaveSet("ttc_eotl_guiding_hand_checks", checked);
      render();
    }));
    container.querySelector("#eotl-open-quests")?.addEventListener("click", () => window.switchTab?.("quests"));
    container.querySelectorAll("[data-eotl-qid]").forEach(btn => btn.addEventListener("click", async () => {
      const qid = Number(btn.dataset.eotlQid);
      const res = await window.pywebview.api.toggle_quest_synced(qid);
      if (res?.ok) {
        const hit = (data.bunker_quests || []).find(x => x.quest_id === qid);
        if (hit) hit.is_completed = res.is_completed;
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        showToast(res.is_completed ? "✓ Misión completada" : "↩ Misión desmarcada");
        render();
      }
    }));
    container.querySelector("#eotl-reset-checks")?.addEventListener("click", () => {
      checked.clear();
      _lsSaveSet("ttc_eotl_guiding_hand_checks", checked);
      render();
      showToast(isEn ? "✓ Checklist reset" : "✓ Checklist reiniciada");
    });
  }

  render();
};
