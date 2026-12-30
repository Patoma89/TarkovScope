/* =====================================================================
   TarkovScope — Quest Planner (Estilo TarkovIndex 1:1, Cero Emojis)
   Unifica Plan de Progresión (Metas -> Secuencia de Raids) y
   Ruta de Incursión (Mapa + Spawn Óptimo -> Extracción).
   ===================================================================== */

window.TTCViews = window.TTCViews || {};

window.TTCViews.renderRaidPlannerView = async function (container, initialSubtab = "progression", preloadedRoute = null) {
  let subtab = initialSubtab === "route" ? "route" : "progression";
  let showAllRaids = false;
  let plannerState = null;

  let rMaps = [];
  let rMapKey = preloadedRoute?.mapKey || "";
  let rMapData = null;
  let rSelectedTasks = new Set(preloadedRoute?.taskNames || []);
  let rOnlyActive = Boolean(preloadedRoute?.taskNames?.length);
  let rFilter = "";
  let rSpawnIdx = -1;
  let rLastPlan = null;
  let rCaption = preloadedRoute?.caption || "";
  let currentMode = String(window.TTC_GAME_MODE || "pvp").toLowerCase();

  const isEnRp = window.TTC_LANG === "en";
  container.innerHTML = `
    <section class="ti-page-hero">
      <div class="ti-page-hero-left">
        <div class="ti-hero-icon-sq">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>
        </div>
        <div style="min-width:0;flex:1">
          <div class="ti-eyebrow">PROGRESSION / QUEST PLANNER</div>
          <h1 class="ti-page-title">Quest Planner</h1>
          <p class="ti-page-sub">${isEnRp ? "Compute optimal raid order from your Trader/Kappa goals and shortest spawn-to-extract route." : "Calculá la secuencia exacta de raids según tus metas y trazá la ruta óptima desde el spawn hasta la extracción."}</p>
        </div>
      </div>
      <div class="ti-page-hero-right">
        <div class="ti-pill-row" id="rp-mode-pills" aria-label="Perfil Quest Planner">
          <button class="ti-pill ${currentMode === "pvp" ? "active" : ""}" data-rp-mode="pvp" type="button">PvP</button>
          <button class="ti-pill ${currentMode === "pve" ? "active" : ""}" data-rp-mode="pve" type="button">PvE</button>
          <button class="ti-pill ${currentMode === "seasonal" ? "active" : ""}" data-rp-mode="seasonal" type="button">Seasonal</button>
        </div>
        <div class="ti-seg-tabs" id="rp-subtabs">
          <button class="ti-seg-btn ${subtab === "progression" ? "active" : ""}" data-st="progression" type="button">${isEnRp ? "Progression Plan" : "Plan de Progresión"}</button>
          <button class="ti-seg-btn ${subtab === "route" ? "active" : ""}" data-st="route" type="button">${isEnRp ? "Raid Route" : "Ruta de Incursión"}</button>
        </div>
      </div>
    </section>
    <div id="rp-body"></div>
  `;

  const body = container.querySelector("#rp-body");
  container.querySelectorAll("#rp-mode-pills [data-rp-mode]").forEach(btn => {
    btn.addEventListener("click", async () => {
      const m = btn.dataset.rpMode;
      const res = await window.pywebview?.api?.set_game_mode?.(m);
      if (res?.ok) {
        currentMode = res.game_mode;
        window.TTC_GAME_MODE = currentMode;
        container.querySelectorAll("#rp-mode-pills [data-rp-mode]").forEach(b => b.classList.toggle("active", b.dataset.rpMode === currentMode));
        rMapData = null;
        plannerState = null;
        await renderCurrent();
        window.showToast?.(`Perfil activo: ${currentMode.toUpperCase()}`);
      }
    });
  });
  container.querySelectorAll("#rp-subtabs .ti-seg-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      subtab = btn.dataset.st;
      container.querySelectorAll("#rp-subtabs .ti-seg-btn").forEach(b => b.classList.toggle("active", b.dataset.st === subtab));
      renderCurrent();
    });
  });

  function setActiveSubtab(nextSub) {
    subtab = nextSub;
    container.querySelectorAll("#rp-subtabs .ti-seg-btn").forEach(b => b.classList.toggle("active", b.dataset.st === subtab));
  }

  /* ================= SUBVISTA A: PLAN DE PROGRESIÓN ================= */
  async function loadAndRenderProgression() {
    body.innerHTML = `<div class="ti-panel" style="padding:28px;text-align:center;color:var(--ti-text-muted)">Calculando plan de progresión…</div>`;
    plannerState = await window.pywebview.api.get_raid_planner_state();
    drawProgression();
  }

  function drawProgression() {
    if (!plannerState || !plannerState.ok) {
      body.innerHTML = `<div class="ti-panel" style="color:var(--ti-red)">Error cargando datos del Quest Planner.</div>`;
      return;
    }
    const cfg = plannerState.config || { faction: "BEAR", player_level: 1, goals: [], reps_display: {} };
    const goals = JSON.parse(JSON.stringify(cfg.goals || []));
    const repsDisplay = Object.assign({}, cfg.reps_display || {});
    const traders = plannerState.traders || [];
    const goalTypes = plannerState.goal_types || [];
    const goalHints = plannerState.goal_hints || {};
    const qNames = plannerState.quest_names || [];

    const summary = plannerState.summary;
    const raids = plannerState.raids || [];
    const visibleRaids = showAllRaids ? raids : raids.slice(0, 8);

    const renderSummaryHtml = () => {
      if (!plannerState.has_data) {
        return `<div class="ti-subcard" style="color:var(--ti-text-muted)">Sin datos de progresión. Abrí Perfil → Sincronizar Caché para descargar los datos.</div>`;
      }
      if (!summary || summary.empty_goals) {
        return `<div class="ti-subcard" style="color:var(--ti-text-muted)">Agregá al menos una meta a la izquierda (nivel de Trader, Kappa, Lightkeeper o Quest) para generar la secuencia de raids.</div>`;
      }

      const targetCards = (summary.targets || []).map(tr => {
        const ok = tr.already_met || tr.reachable;
        const statusTxt = tr.already_met ? "Meta alcanzada" : (tr.reachable ? `+${tr.planned_gain.toFixed(2)} rep` : "Insuficiente");
        const lvlNote = !tr.level_ok ? ` · Nv.${tr.required_player_level} req.` : "";
        return `
          <div class="ti-kpi-box">
            <div class="ti-kpi-lbl">${escapeHtml(tr.trader)} LL${tr.level}</div>
            <div class="ti-kpi-num ${ok ? "green" : ""}" style="font-size:17px;${ok ? "" : "color:var(--ti-red)"}">${escapeHtml(statusTxt)}</div>
            <div class="ti-kpi-sub">Rep: ${tr.current_reputation.toFixed(2)} → ${tr.required_reputation.toFixed(2)}${escapeHtml(lvlNote)}</div>
          </div>
        `;
      }).join("");

      const reqCount = (summary.required || []).length;
      const reqOk = (summary.required || []).filter(r => r.reachable).length;
      const reqCard = reqCount ? `
        <div class="ti-kpi-box">
          <div class="ti-kpi-lbl">Quests requeridas (${reqOk}/${reqCount})</div>
          <div class="ti-kpi-num ${reqOk === reqCount ? "green" : ""}" style="font-size:17px;${reqOk === reqCount ? "" : "color:var(--ti-red)"}">${reqOk === reqCount ? "Todas en plan" : `Faltan ${reqCount - reqOk}`}</div>
          <div class="ti-kpi-sub">${escapeHtml((summary.required || []).map(r => r.name).join(", "))}</div>
        </div>
      ` : "";

      const notesHtml = (summary.notes || []).map(n => `<div style="font-size:12.5px;color:var(--ti-gold)">• ${escapeHtml(n)}</div>`).join("");

      const raidsHtml = visibleRaids.map(raid => `
        <div class="rp-raid-card ${raid.is_next ? "is-next" : ""}">
          <div class="rp-raid-head">
            <div style="font-size:15px;font-weight:800;color:${raid.is_next ? "var(--ti-gold)" : "var(--ti-text)"}">
              ${raid.is_next ? "PRÓXIMA RAID · " : ""}Raid ${raid.number} · ${escapeHtml(raid.map_label)}
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              ${raid.can_route ? `<button class="ti-btn-gold" style="height:30px;padding:0 12px;font-size:12px" data-rp-play="${raid.number}" type="button">Trazar ruta →</button>` : ""}
              <button class="ti-btn-dark" style="height:30px;border-color:var(--ti-green);color:var(--ti-green)" data-rp-complete="${raid.number}" type="button">✓ Completar raid</button>
            </div>
          </div>
          <div style="display:flex;flex-direction:column;gap:5px">
            ${(raid.tasks || []).map(t => `
              <label class="rp-task-row">
                <input type="checkbox" data-rp-task="${escapeHtml(t.task_id)}" ${t.done ? "checked" : ""} />
                <div style="flex:1;min-width:0">
                  <span style="font-weight:700;font-size:13px;color:${t.finishes ? "var(--ti-text)" : "var(--ti-blue)"}">${escapeHtml(t.name)}</span>
                  <span style="font-size:12px;color:var(--ti-text-muted)"> — ${escapeHtml(t.trader)} · ${escapeHtml((t.objectives_labels || []).join(", "))}${t.finishes ? "" : " (parcial)"}</span>
                </div>
              </label>
            `).join("")}
          </div>
        </div>
      `).join("");

      const moreBtnHtml = raids.length > 8
        ? `<button class="ti-btn-dark" id="rp-toggle-all" type="button" style="align-self:center">${showAllRaids ? "Mostrar menos" : `Mostrar las ${raids.length} raids`}</button>`
        : "";

      const offraidHtml = (plannerState.offraid || []).length ? `
        <div class="ti-subcard">
          <div class="ti-eyebrow" style="margin:0">FUERA DE RAID (ENTREGAS, GUNSMITH, ÍTEMS)</div>
          <div style="display:flex;flex-direction:column;gap:4px;font-size:12.5px;color:var(--ti-text-muted)">
            ${plannerState.offraid.map(o => `<div>• <strong style="color:var(--ti-text)">${escapeHtml(o.name)}</strong> (${escapeHtml(o.trader)}): ${escapeHtml((o.labels || []).join(", "))}</div>`).join("")}
          </div>
        </div>
      ` : "";

      const blockedHtml = (plannerState.blocked || []).length
        ? `<div style="font-size:12px;color:var(--ti-red)">No ubicadas en raids: ${escapeHtml(plannerState.blocked.join(", "))}</div>`
        : "";

      return `
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px">${targetCards}${reqCard}</div>
        <div style="font-size:16px;font-weight:800;color:var(--ti-text);margin-top:4px">${summary.n_quests} quests · ${summary.n_raids} raids planificadas</div>
        ${notesHtml}
        ${raids.length ? raidsHtml : `<div style="font-size:13px;color:var(--ti-text-muted)">No hace falta completar más raids para estas metas.</div>`}
        ${moreBtnHtml}
        ${offraidHtml}
        ${blockedHtml}
      `;
    };

    body.innerHTML = `
      <datalist id="rp-quest-datalist">
        ${qNames.map(qn => `<option value="${escapeHtml(qn)}"></option>`).join("")}
      </datalist>
      <div class="rp-layout">
        <div class="ti-panel">
          <div class="ti-eyebrow" style="margin:0">CONFIGURACIÓN Y METAS</div>
          <div class="rp-form-row">
            <span style="font-size:13px;font-weight:700">Facción</span>
            <div class="ti-seg-tabs" id="rp-faction-seg">
              <button class="ti-seg-btn ${cfg.faction === "BEAR" ? "active" : ""}" data-fac="BEAR" type="button" style="height:28px;padding:0 12px;font-size:12px">BEAR</button>
              <button class="ti-seg-btn ${cfg.faction === "USEC" ? "active" : ""}" data-fac="USEC" type="button" style="height:28px;padding:0 12px;font-size:12px">USEC</button>
            </div>
          </div>
          <div class="rp-form-row">
            <span style="font-size:13px;font-weight:700">Nivel PMC</span>
            <input class="ti-input" id="rp-level-in" type="number" min="1" max="79" value="${cfg.player_level || 1}" style="width:74px;height:34px;text-align:center;font-weight:800" />
          </div>

          <div style="border-top:1px solid var(--ti-divider);padding-top:12px">
            <div class="ti-eyebrow" style="margin-bottom:8px">METAS ACTIVAS</div>
            <div id="rp-goals-list" style="display:flex;flex-direction:column;gap:8px"></div>
            <div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:10px">
              <button class="ti-btn-dark" id="rp-add-goal" type="button" style="height:34px;justify-content:center">+ Agregar meta</button>
              <button class="ti-btn-gold" id="rp-calc-plan" type="button" style="height:34px;justify-content:center">Calcular plan</button>
            </div>
          </div>

          <div style="border-top:1px solid var(--ti-divider);padding-top:12px">
            <div class="ti-eyebrow" style="margin:0">REPUTACIÓN ACTUAL (OPCIONAL)</div>
            <div style="font-size:11.5px;color:var(--ti-text-dim);margin:4px 0 8px">Vacío = estimado por quests hechas.</div>
            <div class="rp-rep-grid">
              ${traders.map(t => `
                <div class="rp-rep-cell">
                  <label>${escapeHtml(t)}</label>
                  <input class="ti-input" data-rep-tr="${escapeHtml(t)}" value="${escapeHtml(repsDisplay[t] || "")}" placeholder="auto" />
                </div>
              `).join("")}
            </div>
          </div>

          <div style="font-size:11.5px;color:var(--ti-text-dim)">${plannerState.completed_count || 0} quests completadas sincronizadas.</div>
        </div>

        <div class="ti-panel" id="rp-plan-out">${renderSummaryHtml()}</div>
      </div>
    `;

    const goalsHost = body.querySelector("#rp-goals-list");
    let currentFaction = cfg.faction || "BEAR";

    function renderGoalsList() {
      goalsHost.innerHTML = goals.map((g, idx) => {
        const kind = g.type || "trader";
        let detailHtml = "";
        if (kind === "trader") {
          detailHtml = `
            <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap">
              <select class="ti-select" data-g-trader="${idx}" style="flex:1;min-width:0;height:32px">
                ${traders.map(t => `<option value="${escapeHtml(t)}" ${t === (g.trader || "Prapor") ? "selected" : ""}>${escapeHtml(t)}</option>`).join("")}
              </select>
              <div class="ti-seg-tabs" style="padding:2px">
                ${[2, 3, 4].map(lv => `<button type="button" class="ti-seg-btn ${Number(g.level || 2) === lv ? "active" : ""}" data-g-ll="${idx}:${lv}" style="height:26px;padding:0 9px;font-size:11.5px">LL${lv}</button>`).join("")}
              </div>
            </div>
          `;
        } else if (kind === "quest") {
          detailHtml = `<input class="ti-input" list="rp-quest-datalist" data-g-qname="${idx}" value="${escapeHtml(g.name || "")}" placeholder="Nombre de la quest…" style="width:100%;height:32px" />`;
        } else {
          detailHtml = `<div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(goalHints[kind] || "Calcula todos los requisitos previos.")}</div>`;
        }
        return `
          <div class="ti-subcard" style="padding:10px;gap:8px">
            <div style="display:flex;align-items:center;gap:6px">
              <select class="ti-select" data-g-type="${idx}" style="flex:1;min-width:0;height:32px;font-weight:700">
                ${goalTypes.map(gt => `<option value="${escapeHtml(gt.key)}" ${gt.key === kind ? "selected" : ""}>${escapeHtml(gt.label)}</option>`).join("")}
              </select>
              <button class="ti-btn-dark" data-g-del="${idx}" type="button" style="width:32px;height:32px;padding:0;justify-content:center;flex-shrink:0;color:var(--ti-red)">✕</button>
            </div>
            ${detailHtml}
          </div>
        `;
      }).join("");

      goalsHost.querySelectorAll("[data-g-type]").forEach(sel => sel.addEventListener("change", () => {
        const i = Number(sel.dataset.gType);
        const k = sel.value;
        goals[i] = k === "trader" ? { type: "trader", trader: "Prapor", level: 2 } : (k === "quest" ? { type: "quest", name: "" } : { type: k });
        renderGoalsList(); saveAndRecalc();
      }));
      goalsHost.querySelectorAll("[data-g-del]").forEach(btn => btn.addEventListener("click", () => {
        goals.splice(Number(btn.dataset.gDel), 1); renderGoalsList(); saveAndRecalc();
      }));
      goalsHost.querySelectorAll("[data-g-trader]").forEach(sel => sel.addEventListener("change", () => {
        goals[Number(sel.dataset.gTrader)].trader = sel.value; saveAndRecalc();
      }));
      goalsHost.querySelectorAll("[data-g-ll]").forEach(btn => btn.addEventListener("click", () => {
        const [idxStr, lvStr] = btn.dataset.gLl.split(":");
        goals[Number(idxStr)].level = Number(lvStr); renderGoalsList(); saveAndRecalc();
      }));
      goalsHost.querySelectorAll("[data-g-qname]").forEach(inp => inp.addEventListener("change", () => {
        goals[Number(inp.dataset.gQname)].name = inp.value.trim(); saveAndRecalc();
      }));
    }

    async function saveAndRecalc() {
      const lvl = Math.max(1, Math.min(79, parseInt(body.querySelector("#rp-level-in").value, 10) || 1));
      const reps_input = {};
      body.querySelectorAll("[data-rep-tr]").forEach(inp => { reps_input[inp.dataset.repTr] = inp.value; });
      plannerState = await window.pywebview.api.save_raid_planner_config({ faction: currentFaction, player_level: lvl, goals, reps_input });
      drawProgression();
    }

    renderGoalsList();

    body.querySelectorAll("#rp-faction-seg .ti-seg-btn").forEach(btn => btn.addEventListener("click", () => { currentFaction = btn.dataset.fac; saveAndRecalc(); }));
    body.querySelector("#rp-level-in")?.addEventListener("change", saveAndRecalc);
    body.querySelectorAll("[data-rep-tr]").forEach(inp => inp.addEventListener("change", saveAndRecalc));
    body.querySelector("#rp-calc-plan")?.addEventListener("click", saveAndRecalc);
    body.querySelector("#rp-add-goal")?.addEventListener("click", () => {
      const used = new Set(goals.filter(g => g.type === "trader").map(g => g.trader));
      const nextTr = traders.find(t => !used.has(t)) || "Prapor";
      goals.push({ type: "trader", trader: nextTr, level: 2 });
      renderGoalsList(); saveAndRecalc();
    });
    body.querySelector("#rp-toggle-all")?.addEventListener("click", () => { showAllRaids = !showAllRaids; drawProgression(); });

    body.querySelectorAll("[data-rp-task]").forEach(cb => cb.addEventListener("change", async () => {
      const res = await window.pywebview.api.toggle_raid_planner_task(cb.dataset.rpTask, cb.checked);
      if (res?.ok) {
        plannerState = res.planner;
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        drawProgression();
      }
    }));

    body.querySelectorAll("[data-rp-complete]").forEach(btn => btn.addEventListener("click", async () => {
      const num = Number(btn.dataset.rpComplete);
      const raid = raids.find(r => r.number === num);
      if (!raid) return;
      const finIds = (raid.tasks || []).filter(t => t.finishes).map(t => t.task_id);
      const objKeys = (raid.tasks || []).flatMap(t => t.objective_keys || []);
      const res = await window.pywebview.api.complete_raid_planner_raid(finIds, objKeys);
      if (res?.ok) {
        plannerState = res.planner;
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        showToast(`✓ Raid ${num} completada`);
        drawProgression();
      }
    }));

    body.querySelectorAll("[data-rp-play]").forEach(btn => btn.addEventListener("click", () => {
      const num = Number(btn.dataset.rpPlay);
      const raid = raids.find(r => r.number === num);
      if (!raid) return;
      rMapKey = raid.map_key;
      rSelectedTasks = new Set((raid.tasks || []).map(t => t.name));
      rOnlyActive = true;
      rSpawnIdx = -1;
      rLastPlan = null;
      rCaption = `Raid ${raid.number} · ${raid.map_label}`;
      setActiveSubtab("route");
      loadAndRenderRoute(true);
    }));
  }

  /* ================= SUBVISTA B: RUTA DE INCURSIÓN ================= */
  async function loadAndRenderRoute(autoCompute = false) {
    body.innerHTML = `<div class="ti-panel" style="padding:28px;text-align:center;color:var(--ti-text-muted)">Cargando mapa y misiones…</div>`;
    if (!rMaps.length) rMaps = await window.pywebview.api.get_route_maps_list();
    if (!rMapKey || !rMaps.some(m => m.key === rMapKey)) rMapKey = rMaps[0]?.key || "customs";
    rMapData = await window.pywebview.api.get_route_map_tasks(rMapKey);
    if (autoCompute && rSelectedTasks.size > 0) {
      const res = await window.pywebview.api.compute_optimal_route(rMapKey, Array.from(rSelectedTasks), rSpawnIdx);
      rLastPlan = res?.ok ? res : null;
    }
    drawRoute();
  }

  function buildRouteOverlay(plan) {
    if (!plan || !plan.ok) return "";
    const pts = [];
    if (plan.start && typeof plan.start.x_pct === "number") pts.push({ x: plan.start.x_pct, y: plan.start.y_pct });
    (plan.ordered_stops || []).forEach(s => { if (typeof s.x_pct === "number") pts.push({ x: s.x_pct, y: s.y_pct }); });
    if (plan.extract && typeof plan.extract.x_pct === "number") pts.push({ x: plan.extract.x_pct, y: plan.extract.y_pct });

    const svgLine = pts.length >= 2
      ? `<svg viewBox="0 0 100 100" preserveAspectRatio="none" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:3">
           <polyline points="${pts.map(p => `${p.x},${p.y}`).join(" ")}" fill="none" stroke="#d7b981" stroke-width="0.7" stroke-dasharray="1.6 0.9" stroke-linecap="round" stroke-linejoin="round" />
         </svg>`
      : "";
    const startPin = plan.start && typeof plan.start.x_pct === "number"
      ? `<div class="route-pin start" style="left:${plan.start.x_pct}%;top:${plan.start.y_pct}%">INICIO</div>` : "";
    const stopPins = (plan.ordered_stops || []).map((s, idx) =>
      typeof s.x_pct === "number" ? `<div class="route-pin stop" style="left:${s.x_pct}%;top:${s.y_pct}%" title="${escapeHtml(s.label)}">#${idx + 1} ${escapeHtml(s.quest || "")}</div>` : ""
    ).join("");
    const extPin = plan.extract && typeof plan.extract.x_pct === "number"
      ? `<div class="route-pin extract" style="left:${plan.extract.x_pct}%;top:${plan.extract.y_pct}%">EXIT: ${escapeHtml(plan.extract.name)}</div>` : "";
    return svgLine + startPin + stopPins + extPin;
  }

  function drawRoute() {
    if (!rMapData) return;
    const rq = rFilter.trim().toLowerCase();
    const allTasks = rMapData.tasks || [];
    const filtered = allTasks.filter(t => {
      if (rOnlyActive && !rSelectedTasks.has(String(t.id || t.name))) return false;
      if (rq && !`${t.name} ${t.trader}`.toLowerCase().includes(rq)) return false;
      return true;
    });

    body.innerHTML = `
      <div class="rp-layout">
        <div class="ti-panel" style="max-height:760px">
          <div class="ti-eyebrow" style="margin:0">QUESTS EN EL MAPA</div>
          <select class="ti-select" id="rp-r-map" style="width:100%">
            ${rMaps.map(m => `<option value="${escapeHtml(m.key)}" ${m.key === rMapKey ? "selected" : ""}>${escapeHtml(m.label)}</option>`).join("")}
          </select>
          <input class="ti-input" id="rp-r-search" value="${escapeHtml(rFilter)}" placeholder="Buscar quest en este mapa…" style="width:100%" />
          <label style="display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:600;color:var(--ti-text-muted);cursor:pointer">
            <input type="checkbox" id="rp-r-only" ${rOnlyActive ? "checked" : ""} style="accent-color:var(--ti-gold)" /> Solo activas (${rSelectedTasks.size})
          </label>
          <div style="flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:6px;min-height:280px;max-height:540px">
            ${filtered.map(t => {
              const tid = String(t.id || t.name);
              const isAct = rSelectedTasks.has(tid);
              return `
                <label class="ti-subcard clickable ${isAct ? "is-done" : ""}" style="flex-direction:row;align-items:center;padding:9px 10px;gap:10px;${isAct ? "border-color:var(--ti-gold);background:var(--ti-hover)" : ""}">
                  <input type="checkbox" data-rp-rtask="${escapeHtml(tid)}" ${isAct ? "checked" : ""} style="accent-color:var(--ti-gold)" />
                  <div style="flex:1;min-width:0">
                    <div style="font-weight:700;font-size:13px;color:var(--ti-text)">${escapeHtml(t.name)}</div>
                    <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(t.trader || "")} · ${t.objectives_count || 0} objetivos${t.kappa ? " · Kappa" : ""}</div>
                  </div>
                </label>
              `;
            }).join("") || `<div style="padding:18px;text-align:center;color:var(--ti-text-dim);font-size:12.5px">Ninguna quest coincide.</div>`}
          </div>
        </div>

        <div class="ti-panel">
          <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
            <select class="ti-select" id="rp-r-spawn" style="flex:1;min-width:220px">
              <option value="-1" ${rSpawnIdx < 0 ? "selected" : ""}>Mejor spawn automático</option>
              ${(rMapData.spawns || []).map((s, idx) => `<option value="${idx}" ${idx === rSpawnIdx ? "selected" : ""}>${escapeHtml(s.label || `Spawn #${idx + 1}`)}</option>`).join("")}
            </select>
            <button class="ti-btn-gold" id="rp-r-calc" type="button">Calcular Ruta (${rSelectedTasks.size})</button>
            ${rSelectedTasks.size ? `<button class="ti-btn-dark" id="rp-r-clear" type="button">Limpiar</button>` : ""}
          </div>
          ${rCaption ? `<div style="font-size:12.5px;font-weight:700;color:var(--ti-gold)">Plan cargado: ${escapeHtml(rCaption)}</div>` : ""}
          <div class="map-overlay-container" id="rp-r-stage" style="cursor:zoom-in">
            <img src="${escapeHtml(rMapData.image_url)}" alt="${escapeHtml(rMapData.name)}" />
            <div id="rp-r-pins">${buildRouteOverlay(rLastPlan)}</div>
          </div>
          <div class="ti-subcard" id="rp-r-out" style="color:var(--ti-text-muted)">
            ${rLastPlan?.ok ? `
              <div style="color:var(--ti-green);font-weight:800;margin-bottom:6px">
                ✓ Ruta Óptima (${rLastPlan.exact ? "Exacta" : "Heurística"}) · Spawn: ${escapeHtml(rLastPlan.spawn_label || "Auto")} · ${rLastPlan.total_distance}m · Salida: ${escapeHtml(rLastPlan.extract_name || "Más cercana")}
              </div>
              <ol style="margin-left:18px;color:var(--ti-text-soft);line-height:1.65;font-size:13px">
                ${(rLastPlan.ordered_stops || []).map(s => `<li><strong>${escapeHtml(s.quest || "")}</strong>: ${escapeHtml(s.label.replace(`${s.quest} — `, ""))} <span style="color:var(--ti-gold);font-family:var(--font-mono)">(+${s.distance}m · Σ ${s.cumulative}m)</span></li>`).join("")}
              </ol>
            ` : `Tildá tus quests activas a la izquierda y presioná <strong>Calcular Ruta</strong> para obtener el recorrido más corto con extracción óptima.`}
          </div>
        </div>
      </div>
    `;

    body.querySelector("#rp-r-map")?.addEventListener("change", (e) => {
      rMapKey = e.target.value; rSelectedTasks.clear(); rOnlyActive = false; rSpawnIdx = -1; rLastPlan = null; rCaption = "";
      loadAndRenderRoute(false);
    });
    body.querySelector("#rp-r-search")?.addEventListener("input", (e) => {
      rFilter = e.target.value; drawRoute();
      const inp = body.querySelector("#rp-r-search");
      if (inp) { inp.focus(); inp.setSelectionRange(rFilter.length, rFilter.length); }
    });
    body.querySelector("#rp-r-only")?.addEventListener("change", (e) => { rOnlyActive = e.target.checked; drawRoute(); });
    body.querySelector("#rp-r-spawn")?.addEventListener("change", (e) => { rSpawnIdx = Number(e.target.value); });
    body.querySelector("#rp-r-clear")?.addEventListener("click", () => { rSelectedTasks.clear(); rOnlyActive = false; rLastPlan = null; rCaption = ""; drawRoute(); });
    body.querySelector("#rp-r-stage")?.addEventListener("click", () => {
      const sub = rLastPlan?.ok ? `${rLastPlan.spawn_label || "Auto"} · ${rLastPlan.total_distance}m → ${rLastPlan.extract_name || ""}` : "Rueda del mouse para zoom";
      window.openImageLightbox?.(rMapData.image_url, `Ruta — ${rMapData.name}`, sub, buildRouteOverlay(rLastPlan));
    });
    body.querySelectorAll("[data-rp-rtask]").forEach(cb => cb.addEventListener("change", () => {
      if (cb.checked) rSelectedTasks.add(cb.dataset.rpRtask);
      else rSelectedTasks.delete(cb.dataset.rpRtask);
      const btn = body.querySelector("#rp-r-calc");
      if (btn) btn.textContent = `Calcular Ruta (${rSelectedTasks.size})`;
    }));
    body.querySelector("#rp-r-calc")?.addEventListener("click", async () => {
      const res = await window.pywebview.api.compute_optimal_route(rMapKey, Array.from(rSelectedTasks), rSpawnIdx);
      if (!res?.ok) {
        rLastPlan = null;
        body.querySelector("#rp-r-pins").innerHTML = "";
        body.querySelector("#rp-r-out").innerHTML = `<span style="color:var(--ti-gold)">${escapeHtml(res?.error || "Error calculando ruta")}</span>`;
        return;
      }
      rLastPlan = res;
      drawRoute();
      showToast(`✓ Ruta calculada: ${res.total_distance}m (${res.ordered_stops.length} paradas)`);
    });
  }

  function renderCurrent() {
    if (subtab === "progression") loadAndRenderProgression();
    else loadAndRenderRoute(Boolean(preloadedRoute?.taskNames?.length));
  }

  renderCurrent();
};
