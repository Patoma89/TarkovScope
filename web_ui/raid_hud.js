/* =====================================================================
   TTC v3.1 — Modo "In-Raid" Compacto (Segundo Monitor / 430×780)
   Reloj Dual + Cultistas, Quests activas del mapa, Extracciones,
   Checklist Pre-Raid y Lookup rápido de munición.
   ===================================================================== */

window.TTCRaidHUD = (function () {
  let active = false;
  let activeMapKey = "customs";
  let hudData = null;
  let ammoCache = null;
  let ammoQuery = "";
  let clockTimer = null;

  function isActive() {
    return active;
  }

  function updateClock() {
    if (!active) return;
    const host = document.getElementById("raid-hud-clock-mount");
    if (!host || typeof window.computeTarkovRaidClock !== "function") return;
    const clk = window.computeTarkovRaidClock(Date.now());
    const isEn = window.TTC_LANG === "en";
    host.innerHTML = `
      <div class="raid-hud-clock-grid">
        <div class="raid-hud-clock-slot">
          <span style="font-size:10px;color:var(--ti-text-dim);font-weight:700">${clk.leftIsNight ? (isEn ? "🌙 NIGHT" : "🌙 NOCHE") : (isEn ? "☀️ DAY" : "☀️ DÍA")}</span>
          <span class="raid-hud-clock-time">${clk.leftTime}</span>
        </div>
        <div class="raid-hud-clock-slot">
          <span style="font-size:10px;color:var(--ti-text-dim);font-weight:700">${clk.rightIsNight ? (isEn ? "🌙 NIGHT" : "🌙 NOCHE") : (isEn ? "☀️ DAY" : "☀️ DÍA")}</span>
          <span class="raid-hud-clock-time">${clk.rightTime}</span>
        </div>
      </div>
      <div class="raid-hud-cultist-bar ${clk.cultistsActive ? "is-active" : ""}">
        <span>${clk.cultistsActive ? (isEn ? "🕯️ Cultists ACTIVE" : "🕯️ Cultistas ACTIVOS") : (isEn ? "🕯️ Cultists OFF" : "🕯️ Cultistas OFF")}</span>
        <span style="font-family:var(--font-mono)">${clk.nextChangeLabel}</span>
      </div>
    `;
  }

  function renderAmmoResults(root) {
    const resEl = root.querySelector("#rh-ammo-results");
    if (!resEl) return;
    const q = ammoQuery.trim().toLowerCase();
    if (!q) {
      resEl.innerHTML = `<div style="font-size:11px;color:var(--ti-text-dim)">Buscá munición (ej: M80, BP, 995, AP-20) para ver Daño y Penetración al instante.</div>`;
      return;
    }
    const list = (ammoCache || [])
      .filter(a => `${a.name} ${a.caliber} ${a.caliber_label || ""}`.toLowerCase().includes(q))
      .sort((a, b) => Number(b.penetration_power || 0) - Number(a.penetration_power || 0))
      .slice(0, 8);
    if (!list.length) {
      resEl.innerHTML = `<div style="font-size:11px;color:var(--ti-text-muted)">Sin coincidencias para "${escapeHtml(q)}".</div>`;
      return;
    }
    resEl.innerHTML = list.map(a => {
      const pen = Number(a.penetration_power || 0);
      const col = window.TTCCharts?.penColor?.(pen) || "var(--ti-gold)";
      return `
        <div class="raid-hud-ammo-row">
          <div style="min-width:0;flex:1">
            <div style="font-weight:700;color:var(--ti-text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(a.name)}</div>
            <div style="font-size:10px;color:var(--ti-text-dim)">${escapeHtml(a.caliber_label || a.caliber || "")}</div>
          </div>
          <div style="font-family:var(--font-mono);white-space:nowrap;font-size:11px">
            <span style="color:var(--ti-gold-bright)">D:${a.damage || 0}</span> · <span style="color:${col};font-weight:700">P:${pen}</span>
          </div>
        </div>
      `;
    }).join("");
  }

  function render() {
    const root = document.getElementById("view-raid-hud");
    if (!root || !hudData) return;
    const isEn = window.TTC_LANG === "en";
    const d = hudData;
    const pmcExtracts = (d.extractions || []).filter(e => e.is_pmc);
    const scavExtracts = (d.extractions || []).filter(e => e.is_scav && !e.is_pmc);
    const onTop = Boolean(window.TTCState?.alwaysOnTop);

    root.innerHTML = `
      <div class="raid-hud-card" style="padding:10px">
        <div style="display:flex;align-items:center;gap:6px">
          <select class="ti-select" id="rh-map-sel" style="flex:1;min-width:0;height:30px;font-size:12.5px">
            ${(d.maps || []).map(m => `<option value="${escapeHtml(m.key)}" ${m.key === d.active_map ? "selected" : ""}>${escapeHtml(m.name)}</option>`).join("")}
          </select>
          <button class="hud-pill-btn ${onTop ? "active" : ""}" id="rh-pin-btn" type="button" style="height:30px;flex-shrink:0" title="Always on Top">${onTop ? "📌 ON" : "📌"}</button>
          <button class="ti-btn-gold" id="rh-open-map" type="button" style="height:30px;padding:0 10px;font-size:11.5px;flex-shrink:0">${isEn ? "Map" : "Mapa"}</button>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;font-size:11px;color:var(--ti-text-dim)">
          <span>${escapeHtml(String(d.game_mode || "pvp").toUpperCase())} · ${isEn ? "Lv." : "Nv."}${d.pmc_level || 1}</span>
          <button class="hud-pill-btn" id="rh-exit-btn" type="button" style="height:24px;padding:0 8px;font-size:11px">${isEn ? "← Full app" : "← Vista completa"}</button>
        </div>
      </div>

      <div class="raid-hud-card">
        <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">${isEn ? "TARKOV RAID CLOCK" : "RELOJ IN-RAID"}</div>
        <div id="raid-hud-clock-mount"></div>
      </div>

      <div class="raid-hud-card">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <div class="ti-eyebrow" style="margin:0;color:var(--ti-green)">${d.quests_filtered_by_map ? `${escapeHtml(d.active_map_name)} · QUESTS` : (isEn ? "NEXT QUESTS" : "PRÓXIMAS QUESTS")}</div>
          <span style="font-size:10.5px;color:var(--ti-text-dim)">${(d.quests || []).length}</span>
        </div>
        <div style="display:flex;flex-direction:column;gap:5px;max-height:220px;overflow-y:auto">
          ${(d.quests || []).map(q => `
            <div class="raid-hud-quest-row ${q.is_completed ? "is-done" : ""}">
              <button class="raid-hud-check ${q.is_completed ? "checked" : ""}" data-rh-quest="${q.id}" type="button" aria-label="Toggle quest">${q.is_completed ? "✓" : ""}</button>
              <div style="min-width:0;flex:1">
                <div style="font-size:12px;font-weight:700;color:var(--ti-text);line-height:1.25">${escapeHtml(q.title)} ${q.is_kappa ? `<span style="color:var(--ti-gold);font-size:10px">★</span>` : ""}</div>
                <div style="font-size:10.5px;color:var(--ti-text-dim)">${escapeHtml(q.trader_name)} · ${escapeHtml(q.primary_map)}</div>
              </div>
            </div>
          `).join("") || `<div style="font-size:11.5px;color:var(--ti-text-muted)">${isEn ? "No active quests." : "Sin quests activas."}</div>`}
        </div>
      </div>

      <div class="raid-hud-card">
        <div class="ti-eyebrow" style="margin:0;color:var(--ti-blue)">${isEn ? "EXTRACTIONS" : "EXTRACCIONES"} · ${escapeHtml(d.active_map_name)}</div>
        ${pmcExtracts.length ? `
          <div style="font-size:10.5px;color:var(--ti-green);font-weight:700">PMC (${pmcExtracts.length})</div>
          <div class="raid-hud-chip-grid">
            ${pmcExtracts.map(ex => `<span class="raid-hud-chip pmc" title="${escapeHtml(ex.req || "")}">${escapeHtml(ex.name)}</span>`).join("")}
          </div>
        ` : ""}
        ${scavExtracts.length ? `
          <div style="font-size:10.5px;color:var(--ti-blue);font-weight:700;margin-top:4px">Scav (${scavExtracts.length})</div>
          <div class="raid-hud-chip-grid">
            ${scavExtracts.map(ex => `<span class="raid-hud-chip scav" title="${escapeHtml(ex.req || "")}">${escapeHtml(ex.name)}</span>`).join("")}
          </div>
        ` : ""}
      </div>

      <div class="raid-hud-card">
        <div class="ti-eyebrow" style="margin:0">${isEn ? "QUICK AMMO LOOKUP" : "AMMO RÁPIDA"}</div>
        <input class="ti-input" id="rh-ammo-q" value="${escapeHtml(ammoQuery)}" placeholder="M80, BP, 995, AP-20…" style="height:32px;font-size:12px" />
        <div id="rh-ammo-results" style="display:flex;flex-direction:column;gap:4px"></div>
      </div>

      <div class="raid-hud-card">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <div class="ti-eyebrow" style="margin:0">${isEn ? "PRE-RAID CHECKLIST" : "CHECKLIST PRE-RAID"}</div>
          <button class="hud-pill-btn" id="rh-reset-check" type="button" style="height:22px;padding:0 7px;font-size:10.5px">Reset</button>
        </div>
        <div style="display:flex;flex-direction:column;gap:4px">
          ${(d.preraid_checklist || []).map(it => {
            const lbl = isEn ? (it.label_en || it.label_es || it.label || "") : (it.label_es || it.label_en || it.label || "");
            return `
            <button type="button" data-rh-preraid="${escapeHtml(it.id)}" style="display:flex;align-items:center;gap:8px;width:100%;padding:4px 2px;background:transparent;border:0;text-align:left;cursor:pointer;font-family:var(--font-sans);font-size:11.8px;color:${it.checked ? "var(--ti-text-dim)" : "var(--ti-text-soft)"}">
              <span class="raid-hud-check ${it.checked ? "checked" : ""}">${it.checked ? "✓" : ""}</span>
              <span style="flex:1;min-width:0;line-height:1.3;${it.checked ? "text-decoration:line-through" : ""}">${escapeHtml(lbl)}</span>
            </button>
          `;
          }).join("")}
        </div>
      </div>
    `;

    updateClock();
    renderAmmoResults(root);

    root.querySelector("#rh-map-sel")?.addEventListener("change", async (e) => {
      activeMapKey = e.target.value;
      await refreshData();
    });
    root.querySelector("#rh-open-map")?.addEventListener("click", () => {
      if (d.active_map_image) {
        window.openImageLightbox?.(d.active_map_image, d.active_map_name || "Mapa", `${String(d.game_mode || "pvp").toUpperCase()} · In-Raid`);
      }
    });
    root.querySelector("#rh-pin-btn")?.addEventListener("click", async () => {
      const r = await window.pywebview?.api?.toggle_always_on_top?.();
      if (r?.ok && window.TTCState) {
        window.TTCState.alwaysOnTop = Boolean(r.always_on_top);
        const pb = document.getElementById("prof-ontop");
        if (pb) { pb.textContent = r.always_on_top ? "ON" : "OFF"; pb.classList.toggle("active", Boolean(r.always_on_top)); }
        render();
      }
    });
    root.querySelector("#rh-exit-btn")?.addEventListener("click", () => toggle(false));
    root.querySelectorAll("[data-rh-quest]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const qid = Number(btn.dataset.rhQuest);
        const r = await window.pywebview?.api?.toggle_quest?.(qid);
        if (r?.ok) {
          if (r.command_center) window.renderCommandCenter?.(r.command_center);
          await refreshData();
          showToast(r.is_completed ? "✓ Quest completada" : "Quest desmarcada");
        }
      });
    });
    root.querySelectorAll("[data-rh-preraid]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const r = await window.pywebview?.api?.toggle_preraid_item?.(btn.dataset.rhPreraid);
        if (r?.ok && hudData) {
          hudData.preraid_checklist = r.preraid_checklist || [];
          render();
        }
      });
    });
    root.querySelector("#rh-reset-check")?.addEventListener("click", async () => {
      const r = await window.pywebview?.api?.reset_preraid_checklist?.();
      if (r?.ok && hudData) {
        hudData.preraid_checklist = r.preraid_checklist || [];
        render();
      }
    });
    root.querySelector("#rh-ammo-q")?.addEventListener("input", async (e) => {
      ammoQuery = e.target.value;
      if (!ammoCache) {
        const b = await window.pywebview?.api?.get_ballistics_data?.();
        ammoCache = b?.ammunition || [];
      }
      renderAmmoResults(root);
    });
  }

  async function refreshData() {
    if (!window.pywebview?.api?.get_raid_hud_data) return;
    hudData = await window.pywebview.api.get_raid_hud_data(activeMapKey);
    activeMapKey = hudData?.active_map || activeMapKey;
    render();
  }

  async function toggle(forceState) {
    const next = typeof forceState === "boolean" ? forceState : !active;
    active = next;
    const shell = document.getElementById("app-shell");
    const btn = document.getElementById("btn-raid-hud");
    shell?.classList.toggle("is-raid-hud", active);
    btn?.classList.toggle("active", active);

    await window.pywebview?.api?.set_compact_hud?.(active);

    if (active) {
      await refreshData();
      if (!ammoCache && window.pywebview?.api?.get_ballistics_data) {
        window.pywebview.api.get_ballistics_data().then(b => { ammoCache = b?.ammunition || []; }).catch(() => {});
      }
      clearInterval(clockTimer);
      clockTimer = setInterval(updateClock, 1000);
      showToast("✓ Modo In-Raid activado (Ctrl+Shift+R para salir)");
    } else {
      clearInterval(clockTimer);
      clockTimer = null;
      showToast("✓ Vista completa restaurada");
    }
  }

  return {
    toggle,
    isActive,
    refreshData,
  };
})();
