/* =====================================================================
   TarkovScope — Progresión Estilo TarkovIndex 1:1:
   Quests (Grid + Detalle Inline + Enlace a Quest Planner),
   Traders (Directorio + Detalle LL1–4), Main Story & Road to Kappa
   ===================================================================== */

window.TTCViews = window.TTCViews || {};

const QUEST_MAPS = [
  "TODOS", "Ground Zero", "Customs", "Woods", "Factory",
  "Interchange", "Shoreline", "Reserve", "Lighthouse", "Streets of Tarkov", "The Lab", "End of the Line",
];

function _normalizeRouteMapKey(mapName) {
  const clean = String(mapName || "").trim().toLowerCase();
  const mapDict = {
    "customs": "customs",
    "woods": "woods",
    "shoreline": "shoreline",
    "interchange": "interchange",
    "reserve": "reserve",
    "lighthouse": "lighthouse",
    "factory": "factory",
    "night factory": "factory",
    "the lab": "lab",
    "labs": "lab",
    "ground zero": "groundzero",
    "streets of tarkov": "streetsoftarkov",
    "streets": "streetsoftarkov",
    "end of the line": "endoftheline",
    "endoftheline": "endoftheline",
  };
  return mapDict[clean] || clean.replace(/\s+/g, "");
}

function _buildQuestPinOverlayHtml(pins) {
  return (pins || []).map(p => {
    const tag = escapeHtml(String(p.badge || p.num || ""));
    return `<div class="quest-pin" style="left:${p.x_pct}%;top:${p.y_pct}%" title="${escapeHtml(p.label || "")}">#${tag}</div>`;
  }).join("");
}

function _resolveQuestMapsList(res, q) {
  if (Array.isArray(res?.quest_maps) && res.quest_maps.length) return res.quest_maps;
  const fallbackUrl = res?.route_map_url || res?.map_image_url;
  if (!fallbackUrl) return [];
  return [{
    map_key: _normalizeRouteMapKey(q?.primary_map || ""),
    map_label: q?.primary_map || "Mapa",
    image_url: fallbackUrl,
    calibrated: Boolean(res?.route_map_url),
    pins: res?.quest_pins || [],
  }];
}

function _groupLegendPins(pins) {
  const groups = [];
  const byNum = new Map();
  (pins || []).forEach(p => {
    const n = String(p.num || p.badge || "");
    if (!byNum.has(n)) {
      const rec = { num: n, badges: [String(p.badge || n)], label: p.label || "", count: 1 };
      byNum.set(n, rec);
      groups.push(rec);
    } else {
      const rec = byNum.get(n);
      rec.badges.push(String(p.badge || n));
      rec.count += 1;
    }
  });
  return groups;
}

function _renderQuestMapsSection(res, q, fallbackGuide) {
  const qMaps = _resolveQuestMapsList(res, q);
  if (!qMaps.length) return "";
  const g = fallbackGuide || {};
  return qMaps.map((m, idx) => {
    const pins = m.pins || [];
    const legend = _groupLegendPins(pins);
    const showPlannerBtn = Boolean(m.map_key && m.calibrated);
    return `
      <div class="ti-panel">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
          <div class="ti-eyebrow" style="margin-bottom:0">QUEST MAP · ${escapeHtml(m.map_label || q.primary_map || "")}</div>
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
            ${pins.length ? `<span class="ti-badge gold">${pins.length} marcador(es)</span>` : `<span class="ti-badge">Sin pin GPS exacto</span>`}
            ${showPlannerBtn ? `<button class="ti-btn-dark" data-qm-route="${escapeHtml(m.map_key)}" type="button" style="height:26px;padding:0 10px;font-size:11.5px">Planner →</button>` : ""}
          </div>
        </div>
        <div class="map-overlay-container" data-qm-zoom="${idx}" style="cursor:zoom-in">
          <img src="${escapeHtml(m.image_url)}" alt="${escapeHtml(m.map_label || q.title)}" />
          ${_buildQuestPinOverlayHtml(pins)}
        </div>
        ${legend.length ? `
          <div style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--ti-text-soft)">
            ${legend.map(row => {
              const badgeTxt = row.count > 1 ? `#${row.num} (${row.count} puntos)` : `#${row.badges[0]}`;
              return `<div><strong style="color:var(--ti-gold)">${escapeHtml(badgeTxt)}</strong> ${escapeHtml(row.label)}</div>`;
            }).join("")}
          </div>
        ` : ((g.pois || []).length ? `<div style="font-size:12px;color:var(--ti-text-muted)"><strong>POI / Llaves:</strong> ${escapeHtml([...(g.pois || []), ...(g.keys_required || [])].join(" · "))}</div>` : "")}
      </div>
    `;
  }).join("");
}

function _bindQuestMapsSection(container, res, q) {
  const qMaps = _resolveQuestMapsList(res, q);
  container.querySelectorAll("[data-qm-zoom]").forEach(wrap => wrap.addEventListener("click", () => {
    const m = qMaps[Number(wrap.dataset.qmZoom)];
    if (!m) return;
    const sub = `${q.trader_name || ""} · ${m.map_label || ""}${(m.pins || []).length ? ` · ${m.pins.length} marcador(es)` : ""}`;
    window.openImageLightbox?.(m.image_url, `${q.title} — ${m.map_label}`, sub, _buildQuestPinOverlayHtml(m.pins || []));
  }));
  container.querySelectorAll("[data-qm-route]").forEach(btn => btn.addEventListener("click", (e) => {
    e.stopPropagation();
    window.switchTab?.("raid_planner", {
      subtab: "route",
      preloadedRoute: { mapKey: btn.dataset.qmRoute, taskNames: [q.title], caption: q.title },
    });
  }));
}

/* ================= 1. QUESTS (+ QUEST DETAIL INLINE) ================= */
window.TTCViews.renderQuestsView = async function (container) {
  let qTrader = "TODOS", qMap = "TODOS", qMode = "CORRELATIVE", qSearch = "", qHideDone = false;
  let visibleCount = 48;
  let selectedQuestId = null;

  async function renderDetail(questId) {
    container.innerHTML = `<div class="ti-panel" style="padding:28px;text-align:center;color:var(--ti-text-muted)">Cargando dossier…</div>`;
    const res = await window.pywebview.api.get_quest_guide(questId);
    if (!res || !res.ok) {
      selectedQuestId = null;
      await renderList();
      return;
    }
    const q = res.quest;
    const g = res.guide || {};
    const steps = g.walkthrough_steps || [];
    const qMaps = _resolveQuestMapsList(res, q);
    const routeMapKey = qMaps.find(m => m.calibrated)?.map_key || _normalizeRouteMapKey(q.primary_map);
    const hasMapRoute = Boolean(routeMapKey && routeMapKey !== "anylocation" && routeMapKey !== "cualquiermapa");
    const modeLabel = String(window.TTC_GAME_MODE || "pvp").toUpperCase();

    container.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px">
        <button class="ti-return-btn" id="qd-back" type="button">← Todas las Quests</button>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${hasMapRoute ? `<button class="ti-btn-gold" id="qd-route" type="button">Trazar en Quest Planner →</button>` : ""}
          <button class="${q.is_completed ? "ti-btn-gold" : "ti-btn-dark"}" id="qd-toggle" type="button">
            ${q.is_completed ? "✓ Completada" : "Marcar como completada"}
          </button>
        </div>
      </div>

      <section class="ti-page-hero">
        <div class="ti-page-hero-left" style="align-items:center">
          <div class="ti-quest-thumb" style="width:128px;height:82px">
            <img src="${escapeHtml(q.thumb_url || `/cache/avatars/${String(q.trader_name || "prapor").toLowerCase().replace(/\s+/g, "_")}.png`)}" alt="${escapeHtml(q.title)}" onerror="this.onerror=null;this.src='/cache/avatars/${escapeHtml(String(q.trader_name || "prapor").toLowerCase().replace(/\s+/g, "_"))}.png'" />
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">QUEST / ${escapeHtml(modeLabel)}</div>
            <h1 class="ti-page-title">${escapeHtml(q.title)}</h1>
            <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px;font-size:13px;color:var(--ti-text-muted)">
              <span><strong style="color:var(--ti-text)">${escapeHtml(q.trader_name)}</strong> · Nv.${q.level_req}</span>
              <span>·</span>
              <span style="display:inline-flex;align-items:center;gap:4px">${window.TI.mapPin} ${escapeHtml(q.maps_summary || q.primary_map)}</span>
              ${q.exp ? `<span>· <strong style="color:var(--ti-gold)">+${q.exp.toLocaleString("es-AR")} XP</strong></span>` : ""}
              ${q.is_kappa ? `<span class="ti-badge gold">Kappa</span>` : ""}
              ${q.is_lightkeeper ? `<span class="ti-badge blue">Lightkeeper</span>` : ""}
            </div>
          </div>
        </div>
      </section>

      <div class="ti-detail-2">
        <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin-bottom:0">OBJETIVOS</div>
            <ul style="margin:0 0 0 18px;color:var(--ti-text-soft);line-height:1.7;font-size:13.5px">
              ${(q.objectives_lines || []).map(l => `<li>${escapeHtml(l)}</li>`).join("") || "<li>Revisar objetivos en el juego.</li>"}
            </ul>
          </div>
          ${steps.length ? `
            <div class="ti-panel">
              <div class="ti-eyebrow" style="color:var(--ti-green);margin-bottom:0">WALKTHROUGH</div>
              <ol style="margin:0 0 0 18px;color:var(--ti-text-soft);line-height:1.7;font-size:13px">
                ${steps.map(s => `<li style="margin-bottom:6px">${escapeHtml(typeof s === "string" ? s : (s.detail || s.title || ""))}</li>`).join("")}
              </ol>
            </div>
          ` : ""}
        </div>

        <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
          ${(q.rewards_lines || []).length ? `
            <div class="ti-panel">
              <div class="ti-eyebrow" style="color:var(--ti-blue);margin-bottom:0">RECOMPENSAS</div>
              <div style="font-size:13px;color:var(--ti-text-soft);line-height:1.6">${escapeHtml(q.rewards_lines.join(" · "))}</div>
            </div>
          ` : ""}
          ${(q.prereq_titles || []).length || (q.unlocks_titles || []).length ? `
            <div class="ti-panel">
              <div class="ti-eyebrow" style="margin-bottom:0">CADENA DE QUESTS</div>
              ${(q.prereq_titles || []).length ? `<div style="font-size:13px;color:var(--ti-text-soft)"><strong>Prerrequisitos:</strong> ${escapeHtml(q.prereq_titles.join(", "))}</div>` : ""}
              ${(q.unlocks_titles || []).length ? `<div style="font-size:13px;color:var(--ti-text-muted)"><strong>Desbloquea:</strong> ${escapeHtml(q.unlocks_titles.join(", "))}</div>` : ""}
            </div>
          ` : ""}
          ${_renderQuestMapsSection(res, q, g)}
        </div>
      </div>
    `;

    container.querySelector("#qd-back")?.addEventListener("click", () => { selectedQuestId = null; renderList(); });
    container.querySelector("#qd-toggle")?.addEventListener("click", async () => {
      const tRes = await window.pywebview.api.toggle_quest_synced(q.id);
      if (tRes?.ok) {
        if (tRes.command_center) window.renderCommandCenter?.(tRes.command_center);
        showToast(tRes.is_completed ? "✓ Misión completada" : "↩ Misión desmarcada");
        renderDetail(q.id);
      }
    });
    container.querySelector("#qd-route")?.addEventListener("click", () => {
      window.switchTab?.("raid_planner", {
        subtab: "route",
        preloadedRoute: { mapKey: routeMapKey, taskNames: [q.title], caption: q.title },
      });
    });
    _bindQuestMapsSection(container, res, q);
  }

  async function renderList() {
    if (selectedQuestId !== null) { await renderDetail(selectedQuestId); return; }
    const data = await window.pywebview.api.get_quests_data(qTrader, qMap, qMode, qSearch, qHideDone);
    const pct = data.total ? Math.round((data.done / data.total) * 100) : 0;
    const shown = (data.items || []).slice(0, visibleCount);
    const remaining = Math.max(0, (data.items || []).length - shown.length);
    const modeLabel = String(window.TTC_GAME_MODE || "pvp").toUpperCase();

    const focusWasSearch = document.activeElement?.id === "q-search";
    const selStart = focusWasSearch ? document.activeElement.selectionStart : null;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">QUEST DATABASE / ${escapeHtml(modeLabel)}</div>
            <h1 class="ti-page-title">Quest Intelligence</h1>
            <p class="ti-page-sub">Explorá las ${data.total} misiones, filtrá por comerciante o mapa y conectá tus pendientes al Quest Planner.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-kpi-box" style="min-width:210px">
            <div class="ti-kpi-lbl">Quests completadas</div>
            <div class="ti-kpi-num">${data.done} / ${data.total}</div>
            <div class="ti-progress-track" style="margin-top:6px"><div class="ti-progress-fill" style="width:${pct}%"></div></div>
          </div>
        </div>
      </section>

      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="q-search" value="${escapeHtml(qSearch)}" placeholder="Buscar quests, comerciantes o ubicaciones…" style="flex:1;min-width:220px" />
          <select class="ti-select" id="q-trader">
            <option value="TODOS">Todos los Traders</option>
            ${(data.traders || []).map(t => `<option value="${escapeHtml(t.name)}" ${t.name === qTrader ? "selected" : ""}>${escapeHtml(t.name)}</option>`).join("")}
          </select>
          <select class="ti-select" id="q-map">
            ${QUEST_MAPS.map(m => `<option value="${escapeHtml(m)}" ${m === qMap ? "selected" : ""}>${m === "TODOS" ? "Todas las ubicaciones" : escapeHtml(m)}</option>`).join("")}
          </select>
          <select class="ti-select" id="q-mode">
            <option value="CORRELATIVE" ${qMode === "CORRELATIVE" ? "selected" : ""}>Disponibles / Correlativas</option>
            <option value="KAPPA" ${qMode === "KAPPA" ? "selected" : ""}>Solo Kappa</option>
            <option value="LIGHTKEEPER" ${qMode === "LIGHTKEEPER" ? "selected" : ""}>Solo Lightkeeper</option>
            <option value="ALL" ${qMode === "ALL" ? "selected" : ""}>Todas (${data.total})</option>
          </select>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
          <div class="ti-pill-row">
            <button class="ti-pill ${qHideDone ? "active" : ""}" id="q-hide-done" type="button">Ocultar completadas</button>
            <button class="ti-btn-dark" id="q-clear" type="button" style="height:32px">Limpiar filtros</button>
          </div>
          <span style="font-size:12px;color:var(--ti-text-dim)">${(data.items || []).length} misiones coinciden</span>
        </div>
      </div>

      ${shown.length ? `
        <div class="ti-grid-3">
          ${shown.map(q => {
            const objCount = (q.objectives_lines || []).length;
            return `
              <div class="ti-card-surface ${q.is_done || q.is_completed ? "is-done" : ""}" style="padding:18px;gap:12px">
                <div style="display:flex;align-items:flex-start;gap:12px">
                  <div class="ti-quest-thumb" data-open-q="${q.id}" style="cursor:pointer">
                    <img src="${escapeHtml(q.thumb_url || q.trader_avatar)}" alt="${escapeHtml(q.title)}" loading="lazy" onerror="this.onerror=null;this.src='${escapeHtml(q.trader_avatar)}'" />
                  </div>
                  <div style="flex:1;min-width:0">
                    <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(q.trader_name)} · Nv.${q.level_req}</div>
                    <button type="button" data-open-q="${q.id}" style="background:none;border:none;padding:0;text-align:left;cursor:pointer;font-family:var(--font-sans);font-size:15.5px;font-weight:700;color:var(--ti-text);line-height:1.25;margin-top:2px;max-width:100%;overflow-wrap:break-word">${escapeHtml(q.title)}</button>
                    <div style="font-size:12px;color:var(--ti-green);margin-top:4px">Dossier y guía disponible</div>
                  </div>
                  <button class="ti-check-btn ${q.is_completed ? "checked" : ""}" data-toggle-q="${q.id}" type="button" title="${q.is_completed ? "Completada" : "Marcar completada"}">${window.TI.check}</button>
                </div>

                <div style="display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--ti-text-muted)">
                  ${window.TI.mapPin}
                  <span>${escapeHtml(q.primary_map)}</span>
                  ${q.is_kappa ? `<span class="ti-badge gold" style="margin-left:auto">Kappa</span>` : ""}
                </div>

                <div style="margin-top:auto;display:flex;flex-direction:column;gap:6px">
                  <div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;gap:8px;flex-wrap:wrap;row-gap:6px">
                    <span style="color:var(--ti-text-dim)">${objCount} objetivo(s)</span>
                    <button class="wb-slot-explore-btn" data-quick-q="${q.id}" type="button" title="Vista rápida en panel lateral">Dossier rápido</button>
                    <span style="color:var(--ti-gold);font-weight:700;font-family:var(--font-mono);margin-left:auto;white-space:nowrap">${q.exp ? `+${q.exp.toLocaleString("es-AR")} XP` : ""}</span>
                  </div>
                  <div class="ti-progress-track"><div class="ti-progress-fill" style="width:${q.is_completed ? 100 : 0}%"></div></div>
                </div>
              </div>
            `;
          }).join("")}
        </div>
        ${remaining > 0 ? `<div style="margin-top:16px;text-align:center"><button class="ti-btn-dark" id="q-show-more" type="button">Mostrar más (${remaining} restantes)</button></div>` : ""}
      ` : `<div class="ti-panel" style="text-align:center;color:var(--ti-text-muted);padding:32px">No hay misiones que coincidan con los filtros actuales.</div>`}
    `;

    const sInp = container.querySelector("#q-search");
    if (sInp && focusWasSearch) {
      sInp.focus();
      if (selStart !== null) sInp.setSelectionRange(selStart, selStart);
    }
    let tmr = null;
    sInp?.addEventListener("input", (e) => {
      qSearch = e.target.value;
      clearTimeout(tmr);
      tmr = setTimeout(() => { visibleCount = 48; renderList(); }, 180);
    });
    container.querySelector("#q-trader")?.addEventListener("change", (e) => { qTrader = e.target.value; visibleCount = 48; renderList(); });
    container.querySelector("#q-map")?.addEventListener("change", (e) => { qMap = e.target.value; visibleCount = 48; renderList(); });
    container.querySelector("#q-mode")?.addEventListener("change", (e) => { qMode = e.target.value; visibleCount = 48; renderList(); });
    container.querySelector("#q-hide-done")?.addEventListener("click", () => { qHideDone = !qHideDone; visibleCount = 48; renderList(); });
    container.querySelector("#q-clear")?.addEventListener("click", () => {
      qTrader = "TODOS"; qMap = "TODOS"; qMode = "CORRELATIVE"; qSearch = ""; qHideDone = false; visibleCount = 48;
      renderList();
    });
    container.querySelector("#q-show-more")?.addEventListener("click", () => { visibleCount += 48; renderList(); });

    container.querySelectorAll("[data-toggle-q]").forEach(btn => {
      btn.addEventListener("click", async (e) => {
        e.stopPropagation();
        const res = await window.pywebview.api.toggle_quest_synced(Number(btn.dataset.toggleQ));
        if (res?.ok) {
          if (res.command_center) window.renderCommandCenter?.(res.command_center);
          renderList();
          showToast(res.is_completed ? "✓ Misión completada" : "↩ Misión desmarcada");
        }
      });
    });
    container.querySelectorAll("[data-open-q]").forEach(btn => {
      btn.addEventListener("click", () => { selectedQuestId = Number(btn.dataset.openQ); renderDetail(selectedQuestId); });
    });
    container.querySelectorAll("[data-quick-q]").forEach(btn => {
      btn.addEventListener("click", async (e) => {
        e.stopPropagation();
        if (!window.TTCKit?.openDrawer) return;
        const qid = Number(btn.dataset.quickQ);
        window.TTCKit.openDrawer({
          eyebrow: "QUEST DOSSIER",
          title: "Cargando…",
          html: `<div class="ttc-skeleton" style="height:120px"></div><div class="ttc-skeleton" style="height:90px"></div>`,
        });
        const res = await window.pywebview.api.get_quest_guide(qid);
        if (!res?.ok) { window.TTCKit.closeDrawer(); return; }
        const q = res.quest;
        const g = res.guide || {};
        const steps = g.walkthrough_steps || [];
        window.TTCKit.openDrawer({
          eyebrow: `${q.trader_name || ""} · Nv.${q.level_req || 1} · ${q.primary_map || ""}`,
          title: q.title,
          subtitle: q.exp ? `+${q.exp.toLocaleString("es-AR")} XP` : "",
          badge: q.is_kappa ? `<span class="ti-badge gold">Kappa</span>` : (q.is_completed ? `<span class="ti-badge green">Hecha</span>` : ""),
          html: `
            <div class="ti-subcard">
              <div class="ti-eyebrow" style="margin:0">OBJETIVOS</div>
              <ul style="margin:0 0 0 18px;font-size:12.8px;color:var(--ti-text-soft);line-height:1.6">${(q.objectives_lines || []).map(l => `<li>${escapeHtml(l)}</li>`).join("") || "<li>Revisar en el juego.</li>"}</ul>
            </div>
            ${steps.length ? `<div class="ti-subcard"><div class="ti-eyebrow" style="margin:0;color:var(--ti-green)">WALKTHROUGH</div><ol style="margin:0 0 0 18px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.6">${steps.map(s => `<li style="margin-bottom:4px">${escapeHtml(typeof s === "string" ? s : (s.detail || s.title || ""))}</li>`).join("")}</ol></div>` : ""}
            ${(q.rewards_lines || []).length ? `<div class="ti-subcard"><div class="ti-eyebrow" style="margin:0;color:var(--ti-blue)">RECOMPENSAS</div><div style="font-size:12.5px;color:var(--ti-text-soft)">${escapeHtml(q.rewards_lines.join(" · "))}</div></div>` : ""}
          `,
          actionsHtml: `
            <button class="${q.is_completed ? "ti-btn-dark" : "ti-btn-gold"}" id="dr-q-toggle" type="button">${q.is_completed ? "Desmarcar" : "✓ Marcar completada"}</button>
            <button class="ti-btn-dark" id="dr-q-full" type="button">Abrir ficha completa →</button>
          `,
          onMount: (panel, close) => {
            panel.querySelector("#dr-q-toggle")?.addEventListener("click", async () => {
              const t = await window.pywebview.api.toggle_quest_synced(qid);
              if (t?.ok) {
                if (t.command_center) window.renderCommandCenter?.(t.command_center);
                close();
                renderList();
                showToast(t.is_completed ? "✓ Misión completada" : "↩ Misión desmarcada");
              }
            });
            panel.querySelector("#dr-q-full")?.addEventListener("click", () => { close(); selectedQuestId = qid; renderDetail(qid); });
          },
        });
      });
    });
  }

  await renderList();
};

/* ================= 2. TRADERS (DIRECTORIO + DETALLE LL1-LL4) ================= */
window.TTCViews.renderTradersView = async function (container) {
  const qOverview = await window.pywebview.api.get_quests_data("TODOS", "TODOS", "ALL", "", false);
  const allQuests = qOverview.items || [];
  let selectedTrader = null;
  let activeLL = 1;
  let itemSearch = "";

  const IN_RAID_TRADERS = new Set(["Lightkeeper", "BTR Driver"]);

  function renderDirectory() {
    const traders = qOverview.traders || [];
    const regular = traders.filter(t => !IN_RAID_TRADERS.has(t.name));
    const inRaid = traders.filter(t => IN_RAID_TRADERS.has(t.name));

    const buildTraderCard = (t) => {
      const tQuests = allQuests.filter(q => q.trader_name === t.name);
      const tDone = tQuests.filter(q => q.is_completed).length;
      const pct = tQuests.length ? Math.round((tDone / tQuests.length) * 100) : 0;
      return `
        <button class="ti-card-surface clickable ti-centered-card" data-open-trader="${escapeHtml(t.name)}" type="button">
          <span class="ti-card-corner-arrow">${window.TI.chevron}</span>
          <div class="ti-thumb-box olive" style="width:108px;height:108px;padding:6px;margin:2px auto 0">
            <img src="${escapeHtml(t.avatar_url)}" alt="${escapeHtml(t.name)}" loading="lazy" />
          </div>
          <div>
            <h3 style="font-size:18px;font-weight:700;color:var(--ti-text);margin:0">${escapeHtml(t.name)}</h3>
            <div style="font-size:13px;color:var(--ti-text-dim);margin-top:3px">${tQuests.length} misiones · Lealtad LL1–LL4</div>
          </div>
          <div style="margin-top:auto;width:100%;display:flex;flex-direction:column;gap:6px">
            <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--ti-text-muted)">
              <span>Quests</span>
              <span style="font-family:var(--font-mono);color:var(--ti-gold);font-weight:700">${tDone} / ${tQuests.length}</span>
            </div>
            <div class="ti-progress-track"><div class="ti-progress-fill" style="width:${pct}%"></div></div>
          </div>
        </button>
      `;
    };

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ECONOMY / TRADERS</div>
            <h1 class="ti-page-title">Traders</h1>
            <p class="ti-page-sub">Requisitos de lealtad LL1–LL4, reputación, gasto acumulado y stock oficial por comerciante.</p>
          </div>
        </div>
      </section>

      <h2 style="font-size:16px;font-weight:700;color:var(--ti-text);margin-bottom:12px">Trading menu (${regular.length})</h2>
      <div class="ti-grid-3" style="margin-bottom:26px">${regular.map(buildTraderCard).join("")}</div>

      ${inRaid.length ? `
        <h2 style="font-size:16px;font-weight:700;color:var(--ti-text);margin-bottom:12px">In-raid quest givers (${inRaid.length})</h2>
        <div class="ti-grid-3">${inRaid.map(buildTraderCard).join("")}</div>
      ` : ""}
    `;

    container.querySelectorAll("[data-open-trader]").forEach(btn => {
      btn.addEventListener("click", () => {
        selectedTrader = btn.dataset.openTrader;
        activeLL = 1;
        itemSearch = "";
        renderTraderDetail();
      });
    });
  }

  async function renderTraderDetail() {
    const data = await window.pywebview.api.get_trader_assortment_data(selectedTrader, activeLL);
    const req = data.requirements || {};
    const avatarUrl = `/cache/avatars/${selectedTrader.toLowerCase().replace(/\s+/g, "_")}.png`;

    container.innerHTML = `
      <div style="margin-bottom:14px">
        <button class="ti-return-btn" id="td-back" type="button">← Todos los Traders</button>
      </div>

      <section class="ti-page-hero">
        <div class="ti-page-hero-left" style="align-items:center">
          <div class="ti-thumb-box olive" style="width:78px;height:78px;padding:3px">
            <img src="${escapeHtml(avatarUrl)}" alt="${escapeHtml(selectedTrader)}" onerror="this.style.display='none'" />
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">TRADER / LL1–LL4</div>
            <h1 class="ti-page-title">${escapeHtml(data.trader)}</h1>
            <p class="ti-page-sub">Lealtad LL${data.ll} · Nivel PMC ${req.level || 1} · Reputación mínima ${req.rep ?? 0} · Gasto ${(req.spend || 0).toLocaleString("es-AR")}</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs">
            ${[1, 2, 3, 4].map(lv => `<button class="ti-seg-btn ${activeLL === lv ? "active" : ""}" data-td-ll="${lv}" type="button">LL ${lv}</button>`).join("")}
          </div>
        </div>
      </section>

      <div class="ti-grid-3" style="margin-bottom:16px">
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Nivel PMC</div><div class="ti-kpi-num">Nv.${req.level || 1}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Reputación</div><div class="ti-kpi-num green">${req.rep ?? 0}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Gasto acumulado</div><div class="ti-kpi-num blue">${(req.spend || 0).toLocaleString("es-AR")}</div></div>
      </div>

      ${data.stock_image_url ? `
        <div class="ti-panel" style="margin-bottom:16px">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
            <div class="ti-eyebrow" style="margin:0">STOCK OFICIAL — ${escapeHtml(data.trader)} LL${data.ll}</div>
            <button class="ti-btn-gold" id="td-zoom-stock" type="button" style="height:32px">Ampliar inventario</button>
          </div>
          <img id="td-stock-img" src="${escapeHtml(data.stock_image_url)}" alt="${escapeHtml(data.trader)} LL${data.ll}" style="width:100%;max-height:380px;object-fit:contain;border-radius:8px;background:var(--ti-inset);cursor:zoom-in" onerror="this.style.display='none'" />
        </div>
      ` : `
        <div class="ti-panel" style="margin-bottom:16px">
          <div class="ti-eyebrow" style="margin:0 0 6px 0">STOCK OFICIAL — ${escapeHtml(data.trader)} LL${data.ll}</div>
          <div style="font-size:13px;color:var(--ti-text-muted)">Stock dinámico de ítems sin asegurar y loot vendido por jugadores (sin captura estática LL1–LL4).</div>
        </div>
      `}

      <div class="ti-panel" style="margin-bottom:16px">
        <input class="ti-input" id="td-search" value="${escapeHtml(itemSearch)}" placeholder="Filtrar ítems y desbloqueos de ${escapeHtml(data.trader)}…" />
      </div>

      <div id="td-items-wrap"></div>
    `;

    function drawTraderItems() {
      const q = itemSearch.trim().toLowerCase();
      const filteredItems = (data.items || []).filter(it => !q || `${it.name} ${it.category} ${it.desc}`.toLowerCase().includes(q));
      const host = container.querySelector("#td-items-wrap");
      if (!host) return;
      host.innerHTML = `
        <div class="ti-grid-3">
          ${filteredItems.map(it => `
            <div class="ti-subcard">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
                <span class="ti-eyebrow" style="margin:0">${escapeHtml(it.category || "ITEM")}</span>
                <span style="font-family:var(--font-mono);font-size:12px;font-weight:700;color:var(--ti-green)">${escapeHtml(it.cost || "")}</span>
              </div>
              <strong style="font-size:15px;color:var(--ti-text)">${escapeHtml(it.name)}</strong>
              <div style="font-size:12.5px;color:var(--ti-text-dim);flex:1">${escapeHtml(it.desc || "")}</div>
              <div style="font-size:11.5px;color:var(--ti-text-subtle);border-top:1px solid var(--ti-divider);padding-top:8px">${escapeHtml(it.limit || "Sin límite especial")}</div>
            </div>
          `).join("")}
        </div>
      `;
    }

    drawTraderItems();
    container.querySelector("#td-back")?.addEventListener("click", () => { selectedTrader = null; renderDirectory(); });
    container.querySelectorAll("[data-td-ll]").forEach(b => b.addEventListener("click", () => { activeLL = Number(b.dataset.tdLl); renderTraderDetail(); }));
    const zoomStock = () => window.openImageLightbox?.(data.stock_image_url, `${data.trader} LL${data.ll}`, `Nv.${req.level || 1} · Rep ${req.rep ?? 0}`);
    container.querySelector("#td-zoom-stock")?.addEventListener("click", zoomStock);
    container.querySelector("#td-stock-img")?.addEventListener("click", zoomStock);
    container.querySelector("#td-search")?.addEventListener("input", (e) => {
      itemSearch = e.target.value;
      drawTraderItems();
    });
  }

  renderDirectory();
};

/* ================= 3. MAIN STORY (10 CAPÍTULOS — 1:1 TARKOVINDEX) ================= */
window.TTCViews.renderStoryView = async function (container) {
  const data = await window.pywebview.api.get_story_chapters_data();
  let storyIdx = 0;
  const fmt = (val) => Array.isArray(val) ? val.filter(Boolean).join(" · ") : String(val || "").trim();

  function draw() {
    const isEn = window.TTC_LANG === "en";
    const modeLbl = String(window.TTC_GAME_MODE || "pvp").toUpperCase();
    const chapters = data.chapters || [];
    const completedChapters = chapters.filter(c => (c.total_count || 0) > 0 && (c.completed_count || 0) >= (c.total_count || 0)).length;
    const totalChapters = chapters.length || 10;
    const pctCh = totalChapters ? Math.round((completedChapters / totalChapters) * 100) : 0;
    const endingsDone = (data.endings_done || []).length;
    const endingsTotal = data.endings_total || 4;
    const pctEnd = endingsTotal ? Math.round((endingsDone / endingsTotal) * 100) : 0;

    const totalDone = chapters.reduce((a, c) => a + (c.completed_count || 0), 0);
    const totalObjs = chapters.reduce((a, c) => a + (c.total_count || 0), 0);
    const ch = chapters[storyIdx] || chapters[0];
    if (!ch) {
      container.innerHTML = `<div class="ti-panel" style="color:var(--ti-text-muted)">No hay capítulos disponibles.</div>`;
      return;
    }
    const reqText = fmt(ch.requirements_es || ch.requirements_en);
    const rewText = fmt(ch.rewards_es || ch.rewards);

    container.innerHTML = `
      <div class="ti-view">
        <!-- Your story progress card (1:1 TarkovIndex Screenshot #1) -->
        <div class="ti-card">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
            <div>
              <div class="ti-eyebrow" style="margin:0">${escapeHtml(modeLbl)} · ${isEn ? "Personal progression" : "Progresión personal"}</div>
              <h1 class="ti-section-title" style="font-size:24px;margin-top:4px">${isEn ? "Your story progress" : "Tu progreso en la historia"}</h1>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button class="ti-btn-dark" id="story-go-ice" type="button">Icebreaker ›</button>
              <button class="ti-btn-dark" id="story-go-term" type="button">Terminal ›</button>
              <button class="ti-btn-dark" id="story-go-dash" type="button">Overview ›</button>
            </div>
          </div>

          <div class="ti-grid-2">
            <div class="ti-subcard">
              <div style="display:flex;align-items:center;justify-content:space-between">
                <span style="font-size:13px;font-weight:600;color:var(--ti-text-soft)">📖 ${isEn ? "Chapters completed" : "Capítulos completados"}</span>
                <strong style="font-size:14px;color:var(--ti-green);font-family:var(--font-mono)">${completedChapters} / ${totalChapters}</strong>
              </div>
              <div class="ti-progress-track"><div class="ti-progress-fill" style="width:${pctCh}%"></div></div>
              <div style="font-size:11.5px;color:var(--ti-text-dim)">${totalDone} / ${totalObjs} ${isEn ? "objectives checked" : "objetivos completados"}</div>
            </div>
            <div class="ti-subcard">
              <div style="display:flex;align-items:center;justify-content:space-between">
                <span style="font-size:13px;font-weight:600;color:var(--ti-text-soft)">⚑ ${isEn ? "Endings achieved" : "Finales logrados"}</span>
                <strong style="font-size:14px;color:var(--ti-green);font-family:var(--font-mono)">${endingsDone} / ${endingsTotal}</strong>
              </div>
              <div class="ti-progress-track"><div class="ti-progress-fill" style="width:${pctEnd}%"></div></div>
              <div style="font-size:11.5px;color:var(--ti-text-dim)">${isEn ? "Track Savior, Debtor, Survivor & Fallen inside Terminal." : "Marcá Savior, Debtor, Survivor y Fallen dentro de Terminal."}</div>
            </div>
          </div>

          <div style="font-size:12px;color:var(--ti-text-muted)">
            💾 ${isEn
              ? "Offline progress is stored locally per mode (PvP / PvE / Seasonal) in SQLite. Record your in-game milestones manually."
              : "El progreso offline se guarda localmente por perfil (PvP / PvE / Seasonal) en SQLite."}
          </div>
        </div>

        <!-- Featured horizontal Unlock Lightkeeper promo card (1:1 TarkovIndex Screenshot #1) -->
        <div class="ti-card" style="flex-direction:row;align-items:center;gap:20px;flex-wrap:wrap">
          <div style="width:128px;height:128px;border-radius:10px;overflow:hidden;border:1px solid var(--ti-border-strong);background:var(--ti-inset);flex-shrink:0">
            <img src="/cache/avatars/lightkeeper.png" alt="Lightkeeper" style="width:100%;height:100%;object-fit:cover" />
          </div>
          <div style="flex:1;min-width:min(260px,100%);display:flex;flex-direction:column;gap:8px">
            <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">PROGRESSION GUIDE / LIGHTHOUSE</div>
            <h2 style="font-size:22px;font-weight:800;margin:0;color:var(--ti-text)">Unlock Lightkeeper — To the Light</h2>
            <p style="margin:0;font-size:13px;color:var(--ti-text-muted);line-height:1.5">${isEn
              ? "Follow the access questline, check the unlock requirements and explore the illustrated objectives before visiting Lightkeeper."
              : "Seguí la cadena de acceso, revisá los requisitos previos y explorá las referencias ilustradas antes de visitar a Lightkeeper."}</p>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:2px">
              <span class="ti-badge">9 quest guides</span>
              <span class="ti-badge">Access requirements</span>
              <span class="ti-badge">Illustrated objectives</span>
            </div>
            <div style="margin-top:4px">
              <button class="ti-btn-gold" id="story-go-lk" type="button">${isEn ? "Open Lightkeeper guide" : "Abrir guía Lightkeeper"} ›</button>
            </div>
          </div>
        </div>

        <div class="rp-layout">
          <div class="ti-panel" style="padding:14px;gap:8px">
            ${chapters.map((c, idx) => `
              <button class="ti-subcard clickable ${idx === storyIdx ? "is-done" : ""}" data-ch="${idx}" type="button" style="flex-direction:row;align-items:center;padding:10px 12px;${idx === storyIdx ? "border-color:var(--ti-gold);background:var(--ti-hover)" : ""}">
                ${c.icon_url ? `<img src="${escapeHtml(c.icon_url)}" alt="${escapeHtml(c.title || "Capítulo")}" loading="lazy" decoding="async" style="width:36px;height:36px;object-fit:contain;border-radius:6px;flex-shrink:0" onerror="this.style.display='none'" />` : ""}
                <div style="flex:1;min-width:0">
                  <div style="font-weight:700;font-size:13.5px;color:var(--ti-text)">${c.chapter_number || idx + 1}. ${escapeHtml(c.title || "")}</div>
                  <div style="font-size:11.5px;color:var(--ti-gold)">${c.completed_count || 0} / ${c.total_count || 0} objetivos</div>
                </div>
              </button>
            `).join("")}
          </div>

          <div class="ti-panel" style="gap:16px">
            ${ch.banner_url ? `<img src="${escapeHtml(ch.banner_url)}" alt="${escapeHtml(ch.title)}" style="width:100%;max-height:200px;object-fit:cover;border-radius:8px;border:1px solid var(--ti-border)" onerror="this.style.display='none'" />` : ""}
            <h2 style="font-size:24px;font-weight:800;color:var(--ti-gold)">${isEn ? "Chapter" : "Capítulo"} ${ch.chapter_number || storyIdx + 1}: ${escapeHtml(ch.title || "")}</h2>
            ${reqText ? `<div class="ti-subcard"><strong style="color:var(--ti-gold);font-size:12.5px">${isEn ? "Requirements:" : "Requisitos:"}</strong><div style="color:var(--ti-text-soft);font-size:13px">${escapeHtml(reqText)}</div></div>` : ""}

            <div class="ti-subcard">
              <div class="ti-eyebrow" style="color:var(--ti-green);margin-bottom:4px">${isEn ? "OBJECTIVES" : "OBJETIVOS"} (${ch.completed_count || 0}/${ch.total_count || 0})</div>
              ${(ch.objectives || []).map(obj => `
                <div style="display:flex;align-items:center;gap:10px;padding:6px 0;border-bottom:1px solid var(--ti-divider)">
                  <button class="ti-check-btn ${obj.is_completed ? "checked" : ""}" data-sq="${escapeHtml(obj.id)}" type="button">${window.TI.check}</button>
                  <div style="flex:1;font-size:13px;color:${obj.is_completed ? "var(--ti-green)" : "var(--ti-text-soft)"}">
                    ${escapeHtml(isEn ? (obj.text || obj.text_es || "") : (obj.text_es || obj.text || ""))}
                    ${obj.optional ? `<span class="ti-badge" style="margin-left:6px">Optional</span>` : ""}
                    ${obj.fir ? `<span class="ti-badge gold" style="margin-left:6px">FiR</span>` : ""}
                  </div>
                </div>
              `).join("")}
            </div>

            ${(ch.guide_steps || []).length ? `
              <div class="ti-subcard">
                <div class="ti-eyebrow" style="margin-bottom:4px">${isEn ? "STEP-BY-STEP WALKTHROUGH" : "GUÍA PASO A PASO"}</div>
                ${ch.guide_steps.map(gs => `
                  <div style="padding-bottom:10px;border-bottom:1px solid var(--ti-divider)">
                    <strong style="color:var(--ti-text);font-size:14px">${escapeHtml(isEn ? (gs.title || gs.title_es || "") : (gs.title_es || gs.title || ""))}</strong>
                    <p style="margin-top:4px;font-size:13px;color:var(--ti-text-muted);line-height:1.55">${escapeHtml(isEn ? (gs.walkthrough_en || gs.text || gs.walkthrough_es || "") : (gs.walkthrough_es || gs.text || gs.walkthrough_en || ""))}</p>
                    ${(gs.gallery || []).length ? `<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">${gs.gallery.map(im => `<img class="story-gal-img" alt="${escapeHtml(im.caption_es || im.caption || gs.title_es || "Captura de guía")}" data-gal-src="${escapeHtml(im.url)}" data-gal-cap="${escapeHtml(im.caption_es || im.caption || gs.title_es || "")}" src="${escapeHtml(im.url)}" style="height:105px;border-radius:6px;border:1px solid var(--ti-border-strong);cursor:zoom-in" loading="lazy" decoding="async" onerror="this.style.display='none'" />`).join("")}</div>` : ""}
                  </div>
                `).join("")}
              </div>
            ` : ""}
            ${rewText ? `<div class="ti-subcard"><strong style="color:var(--ti-blue);font-size:12.5px">${isEn ? "Rewards:" : "Recompensas:"}</strong><div style="font-size:13px;color:var(--ti-text-soft)">${escapeHtml(rewText)}</div></div>` : ""}
          </div>
        </div>
      </div>
    `;

    container.querySelector("#story-go-lk")?.addEventListener("click", () => window.switchTab?.("lightkeeper"));
    container.querySelector("#story-go-ice")?.addEventListener("click", () => window.switchTab?.("icebreaker"));
    container.querySelector("#story-go-term")?.addEventListener("click", () => window.switchTab?.("terminal"));
    container.querySelector("#story-go-dash")?.addEventListener("click", () => window.switchTab?.("command_center"));
    container.querySelectorAll("[data-ch]").forEach(b => b.addEventListener("click", () => { storyIdx = Number(b.dataset.ch); draw(); }));
    container.querySelectorAll(".story-gal-img").forEach(im => im.addEventListener("click", () => {
      window.openImageLightbox?.(im.dataset.galSrc, `Cap. ${ch.chapter_number || storyIdx + 1}: ${ch.title}`, im.dataset.galCap || "");
    }));
    container.querySelectorAll("[data-sq]").forEach(b => b.addEventListener("click", async () => {
      const res = await window.pywebview.api.toggle_story_quest(b.dataset.sq);
      const obj = (ch.objectives || []).find(s => String(s.id) === String(b.dataset.sq));
      if (obj && res?.ok) {
        obj.is_completed = res.is_completed;
        ch.completed_count = (ch.objectives || []).filter(s => s.is_completed).length;
        draw();
      }
    }));
  }

  draw();
};

/* ================= 4. ROAD TO KAPPA ================= */
window.TTCViews.renderKappaView = async function (container) {
  const [ccData, qData] = await Promise.all([
    window.pywebview.api.get_command_center_data(),
    window.pywebview.api.get_quests_data("TODOS", "TODOS", "KAPPA", "", false),
  ]);
  let subtab = "collector"; // collector | quests
  let kItems = ccData.kappa_items || [];
  let qItems = qData.items || [];
  let filter = "all"; // all | pending
  let search = "";

  function drawList() {
    const doneK = kItems.filter(i => i.collected).length;
    const totalK = kItems.length;
    const pctK = totalK ? Math.round((doneK / totalK) * 100) : 0;
    const doneQ = qItems.filter(q => q.is_completed).length;
    const q = search.trim().toLowerCase();

    const filteredK = kItems.filter(it => (filter === "all" || !it.collected) && (!q || `${it.name} ${it.boss_or_spot}`.toLowerCase().includes(q)));
    const filteredQ = qItems.filter(qt => (filter === "all" || !qt.is_completed) && (!q || `${qt.title} ${qt.trader_name} ${qt.primary_map}`.toLowerCase().includes(q)));

    const subEl = container.querySelector("#rk-hero-sub");
    if (subEl) subEl.textContent = `${doneK}/${totalK} ítems de Collector en alijo · ${doneQ}/${qItems.length} misiones obligatorias Kappa completadas.`;
    const tabCol = container.querySelector("[data-kst='collector']");
    if (tabCol) { tabCol.textContent = `Collector (${doneK}/${totalK})`; tabCol.classList.toggle("active", subtab === "collector"); }
    const tabQ = container.querySelector("[data-kst='quests']");
    if (tabQ) { tabQ.textContent = `Quests Kappa (${doneQ}/${qItems.length})`; tabQ.classList.toggle("active", subtab === "quests"); }
    const barEl = container.querySelector("#rk-prog-fill");
    if (barEl) barEl.style.width = `${pctK}%`;

    const wrap = container.querySelector("#rk-list-wrap");
    if (!wrap) return;
    wrap.innerHTML = subtab === "collector" ? `
      <div class="ti-grid-3">
        ${filteredK.map(it => `
          <div class="ti-card-surface ${it.collected ? "is-done" : ""}" style="flex-direction:row;align-items:center;padding:14px 16px;gap:12px">
            <div class="ti-thumb-box" style="width:72px;height:72px">
              <img src="${escapeHtml(it.icon_url)}" alt="${escapeHtml(it.name)}" loading="lazy" />
            </div>
            <div style="flex:1;min-width:0">
              <div style="font-size:14.5px;font-weight:700;color:var(--ti-text)">${escapeHtml(it.name)}</div>
              <div style="font-size:12px;color:var(--ti-text-dim);margin-top:2px">${escapeHtml(it.boss_or_spot || "Found in Raid")}</div>
            </div>
            <button class="ti-check-btn ${it.collected ? "checked" : ""}" data-kname="${escapeHtml(it.name)}" type="button">${window.TI.check}</button>
          </div>
        `).join("")}
      </div>
    ` : `
      <div class="ti-grid-3">
        ${filteredQ.map(qt => `
          <div class="ti-card-surface ${qt.is_completed ? "is-done" : ""}" style="padding:16px;gap:10px">
            <div style="display:flex;align-items:center;gap:10px">
              <div class="ti-thumb-box olive" style="width:56px;height:56px;padding:2px">
                <img src="${escapeHtml(qt.trader_avatar)}" alt="${escapeHtml(qt.trader_name)}" loading="lazy" />
              </div>
              <div style="flex:1;min-width:0">
                <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(qt.trader_name)} · Nv.${qt.level_req}</div>
                <div style="font-size:14.5px;font-weight:700;color:var(--ti-text)">${escapeHtml(qt.title)}</div>
              </div>
              <button class="ti-check-btn ${qt.is_completed ? "checked" : ""}" data-rkq="${qt.id}" type="button">${window.TI.check}</button>
            </div>
            <div style="font-size:12px;color:var(--ti-text-dim);display:flex;align-items:center;gap:5px">${window.TI.mapPin} ${escapeHtml(qt.primary_map)}</div>
          </div>
        `).join("")}
      </div>
    `;

    wrap.querySelectorAll("[data-kname]").forEach(b => b.addEventListener("click", async () => {
      const res = await window.pywebview.api.toggle_kappa_item(b.dataset.kname);
      if (res?.ok) {
        const it = kItems.find(x => x.name === b.dataset.kname);
        if (it) it.collected = res.collected;
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        drawList();
      }
    }));
    wrap.querySelectorAll("[data-rkq]").forEach(b => b.addEventListener("click", async () => {
      const id = Number(b.dataset.rkq);
      const res = await window.pywebview.api.toggle_quest_synced(id);
      if (res?.ok) {
        const qt = qItems.find(x => x.id === id);
        if (qt) qt.is_completed = res.is_completed;
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        drawList();
      }
    }));
  }

  function draw() {
    const doneK = kItems.filter(i => i.collected).length;
    const totalK = kItems.length;
    const pctK = totalK ? Math.round((doneK / totalK) * 100) : 0;
    const doneQ = qItems.filter(q => q.is_completed).length;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">PROGRESSION / ROAD TO KAPPA</div>
            <h1 class="ti-page-title">Road to Kappa</h1>
            <p class="ti-page-sub" id="rk-hero-sub">${doneK}/${totalK} ítems de Collector en alijo · ${doneQ}/${qItems.length} misiones obligatorias Kappa completadas.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs">
            <button class="ti-seg-btn ${subtab === "collector" ? "active" : ""}" data-kst="collector" type="button">Collector (${doneK}/${totalK})</button>
            <button class="ti-seg-btn ${subtab === "quests" ? "active" : ""}" data-kst="quests" type="button">Quests Kappa (${doneQ}/${qItems.length})</button>
          </div>
        </div>
      </section>

      <div class="ti-panel" style="margin-bottom:16px">
        <div class="ti-progress-track"><div class="ti-progress-fill" id="rk-prog-fill" style="width:${pctK}%"></div></div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="rk-q" value="${escapeHtml(search)}" placeholder="Buscar ítem Collector o quest Kappa…" style="flex:1;min-width:220px" />
          <div class="ti-pill-row">
            <button class="ti-pill ${filter === "all" ? "active" : ""}" data-rkf="all" type="button">Todos</button>
            <button class="ti-pill ${filter === "pending" ? "active" : ""}" data-rkf="pending" type="button">Pendientes</button>
          </div>
        </div>
      </div>

      <div id="rk-list-wrap"></div>
    `;

    container.querySelectorAll("[data-kst]").forEach(b => b.addEventListener("click", () => { subtab = b.dataset.kst; drawList(); }));
    container.querySelectorAll("[data-rkf]").forEach(b => b.addEventListener("click", () => {
      filter = b.dataset.rkf;
      container.querySelectorAll("[data-rkf]").forEach(x => x.classList.toggle("active", x.dataset.rkf === filter));
      drawList();
    }));
    container.querySelector("#rk-q")?.addEventListener("input", (e) => {
      search = e.target.value;
      drawList();
    });
    drawList();
  }

  draw();
};

/* ================= 5. LIGHTKEEPER (RÉPLICA 1:1 TARKOVINDEX) ================= */
window.TTCViews.renderLightkeeperView = async function (container) {
  let data = await window.pywebview.api.get_lightkeeper_data();
  let currentStepId = "ttl_01";
  let selectedLkQuestId = null;

  async function renderLkQuestDetail(qid) {
    const res = await window.pywebview.api.get_quest_guide(qid);
    if (!res?.ok) { selectedLkQuestId = null; draw(); return; }
    const q = res.quest;
    const g = res.guide || {};
    const steps = g.walkthrough_steps || [];
    const isEn = window.TTC_LANG === "en";

    container.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px">
        <button class="ti-return-btn" id="lk-q-back" type="button">← Lightkeeper</button>
        <button class="${q.is_completed ? "ti-btn-gold" : "ti-btn-dark"}" id="lk-q-toggle" type="button">
          ${q.is_completed ? (isEn ? "✓ Completed" : "✓ Completada") : (isEn ? "Mark as completed" : "Marcar como completada")}
        </button>
      </div>
      <section class="ti-page-hero">
        <div class="ti-page-hero-left" style="align-items:center">
          <div class="ti-quest-thumb" style="width:120px;height:78px">
            <img src="${escapeHtml(q.thumb_url || "/cache/avatars/lightkeeper.png")}" alt="${escapeHtml(q.title)}" onerror="this.onerror=null;this.src='/cache/avatars/lightkeeper.png'" />
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">LIGHTKEEPER QUEST</div>
            <h1 class="ti-page-title">${escapeHtml(q.title)}</h1>
            <div style="font-size:13px;color:var(--ti-text-muted);margin-top:6px">${escapeHtml(q.trader_name)} · Nv.${q.level_req} · ${escapeHtml(q.maps_summary || q.primary_map)}</div>
          </div>
        </div>
      </section>
      <div class="ti-detail-2">
        <div style="display:flex;flex-direction:column;gap:14px">
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin:0">${isEn ? "OBJECTIVES" : "OBJETIVOS"}</div>
            <ul style="margin:0 0 0 18px;font-size:13.5px;color:var(--ti-text-soft);line-height:1.7">
              ${(q.objectives_lines || []).map(l => `<li>${escapeHtml(l)}</li>`).join("") || "<li>Revisar objetivos en Lighthouse.</li>"}
            </ul>
          </div>
          ${steps.length ? `
            <div class="ti-panel">
              <div class="ti-eyebrow" style="color:var(--ti-green);margin:0">WALKTHROUGH</div>
              <ol style="margin:0 0 0 18px;font-size:13px;color:var(--ti-text-soft);line-height:1.65">
                ${steps.map(s => `<li>${escapeHtml(typeof s === "string" ? s : (s.detail || s.title || ""))}</li>`).join("")}
              </ol>
            </div>
          ` : ""}
        </div>
        <div style="display:flex;flex-direction:column;gap:14px">
          ${(q.rewards_lines || []).length ? `<div class="ti-panel"><div class="ti-eyebrow" style="color:var(--ti-blue);margin:0">REWARDS</div><div style="font-size:13px;color:var(--ti-text-soft);line-height:1.6">${escapeHtml(q.rewards_lines.join(" · "))}</div></div>` : ""}
          ${_renderQuestMapsSection(res, q, g)}
        </div>
      </div>
    `;
    container.querySelector("#lk-q-back")?.addEventListener("click", () => { selectedLkQuestId = null; draw(); });
    container.querySelector("#lk-q-toggle")?.addEventListener("click", async () => {
      const tr = await window.pywebview.api.toggle_quest_synced(q.id);
      if (tr?.ok) {
        const match = (data.quests || []).find(x => x.id === q.id);
        if (match) match.is_completed = tr.is_completed;
        if (tr.command_center) window.renderCommandCenter?.(tr.command_center);
        showToast(tr.is_completed ? "✓ Misión completada" : "↩ Misión desmarcada");
        renderLkQuestDetail(q.id);
      }
    });
    _bindQuestMapsSection(container, res, q);
  }

  function draw() {
    if (selectedLkQuestId !== null) { renderLkQuestDetail(selectedLkQuestId); return; }
    const isEn = window.TTC_LANG === "en";
    const meta = data.meta || {};
    const prereqs = data.prerequisites || [];
    const steps = data.to_the_light || [];
    const doneSteps = steps.filter(s => s.completed).length;
    const currentStep = steps.find(s => s.id === currentStepId) || steps[0] || {};
    const curRefs = currentStep.references || [];
    const curObjs = isEn ? (currentStep.objectives_en || []) : (currentStep.objectives_es || []);
    const curWalk = isEn ? currentStep.walkthrough_en : currentStep.walkthrough_es;
    const lkQuests = data.quests || [];
    const rewards = data.rewards || [];

    container.innerHTML = `
      <div class="ti-view">
        <!-- Top breadcrumb bar (Screenshot #2) -->
        <div class="ti-top-crumb-bar">
          <button class="ti-crumb-pill gold" id="lk-back-story" type="button">← ${isEn ? "Back to Main Story" : "Volver a Main Story"}</button>
          <button class="ti-crumb-pill" id="lk-go-quests" type="button">Quest Intelligence</button>
          <span class="ti-crumb-pill" style="cursor:default">Lightkeeper</span>
        </div>

        <!-- Unlock Lightkeeper editorial hero + reference portrait right (Screenshot #2) -->
        <div class="ti-card" style="flex-direction:row;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap">
          <div style="flex:1;min-width:min(260px,100%);display:flex;flex-direction:column;gap:8px">
            <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">LIGHTKEEPER ACCESS / TO THE LIGHT</div>
            <h1 class="ti-page-title" style="margin:0">Unlock Lightkeeper</h1>
            <p class="ti-page-sub" style="margin:0">${escapeHtml(isEn ? (meta.patch_note || "The reworked access chain introduced in patch 1.1.5.0.") : (meta.patch_note_es || "Cadena de acceso rediseñada introducida en el parche 1.1.5.0."))}</p>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">
              <button class="ti-btn-dark" id="lk-scroll-ttl" type="button">Start To the Light ›</button>
              <button class="ti-btn-dark" id="lk-go-traders" type="button">Trader profile ›</button>
              <span class="ti-badge gold">To the Light: ${doneSteps} / ${steps.length}</span>
            </div>
          </div>
          <div class="ti-subcard" style="align-items:center;width:min(220px,100%);flex-shrink:0;padding:14px">
            <div style="width:92px;height:92px;border-radius:10px;overflow:hidden;border:1px solid var(--ti-border-strong)">
              <img src="${escapeHtml(meta.avatar_url || "/cache/avatars/lightkeeper.png")}" alt="Lightkeeper" style="width:100%;height:100%;object-fit:cover" />
            </div>
            <div style="font-size:11.5px;color:var(--ti-text-muted);text-align:center">Lightkeeper · reference portrait</div>
          </div>
        </div>

        <!-- PREREQUISITES / Before starting 3-col cards (Screenshot #2) -->
        <div class="ti-card">
          <div class="ti-eyebrow" style="color:var(--ti-gold);margin:0">PREREQUISITES</div>
          <h2 class="ti-section-title">${isEn ? "Before starting" : "Antes de empezar"}</h2>
          <div class="ti-grid-3">
            ${prereqs.map(p => `
              <div class="ti-subcard">
                <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(isEn ? p.eyebrow_en : p.eyebrow_es)}</div>
                <strong style="font-size:20px;color:var(--ti-text)">${escapeHtml(p.headline)}</strong>
                <p style="margin:2px 0 0 0;font-size:12.5px;color:var(--ti-text-soft);line-height:1.5">${escapeHtml(isEn ? p.body_en : p.body_es)}</p>
              </div>
            `).join("")}
          </div>
        </div>

        <!-- Lightkeeper questline 3-col route grid (elegir quest primero) -->
        <div class="ti-card" id="lk-ttl-section">
          <div class="ti-section-head">
            <div>
              <h2 class="ti-section-title">📖 ${isEn ? "Lightkeeper questline" : "Cadena de misiones de Lightkeeper"}</h2>
              <p class="ti-section-sub">${isEn ? "Select a quest to inspect its walkthrough, objectives and reference gallery below." : "Elegí una misión para ver su guía, objetivos y capturas de ubicación abajo."}</p>
            </div>
            <span class="ti-badge">${doneSteps} / ${steps.length}</span>
          </div>
          <div class="ti-lk-route-grid">
            ${steps.map((st, idx) => {
              const isCur = st.id === currentStep.id;
              return `
                <div class="ti-lk-route-card ${isCur ? "is-current" : ""} ${st.completed ? "is-done" : ""}" data-lk-open="${escapeHtml(st.id)}">
                  <div style="display:flex;align-items:center;justify-content:space-between;gap:6px">
                    <span style="font-size:11.5px;color:${isCur ? "var(--ti-gold)" : "var(--ti-text-muted)"};font-weight:700">
                      ${isCur ? (isEn ? "Current quest" : "Misión seleccionada") : `Main route · ${idx + 1}`}
                    </span>
                    <button class="ti-check-btn ${st.completed ? "checked" : ""}" data-lk-chk="${escapeHtml(st.id)}" type="button" style="width:24px;height:24px" title="Toggle">${window.TI.check}</button>
                  </div>
                  <strong style="font-size:14px;color:var(--ti-text)">To the Light — ${escapeHtml(st.title)}</strong>
                  <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(st.trader)} · ${escapeHtml(st.location_label)}</div>
                </div>
              `;
            }).join("")}
          </div>
        </div>

        <!-- Active quest details first, then reference screenshots and maps -->
        <div class="ti-card" id="lk-refs-card">
          <div class="ti-subcard" id="lk-active-step-card" style="border-color:var(--ti-gold)">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
              <div>
                <strong style="font-size:16px;color:var(--ti-gold)">To the Light — ${escapeHtml(currentStep.title || "")}</strong>
                <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(currentStep.trader || "")} · ${escapeHtml(currentStep.location_label || "")}</div>
              </div>
              <button class="filter-pill ${currentStep.completed ? "active" : ""}" data-lk-chk="${escapeHtml(currentStep.id || "")}" type="button">
                ${currentStep.completed ? (isEn ? "✓ Step Completed" : "✓ Paso Completado") : (isEn ? "Mark Step Completed" : "Marcar Paso Completado")}
              </button>
            </div>
            ${curWalk ? `<div style="font-size:13px;color:var(--ti-text-soft);line-height:1.55">${escapeHtml(curWalk)}</div>` : ""}
            ${curObjs.length ? `<ul style="margin:2px 0 0 18px;font-size:12.5px;color:var(--ti-text-muted);line-height:1.55">${curObjs.map(o => `<li>${escapeHtml(o)}</li>`).join("")}</ul>` : ""}
            ${(currentStep.items_required || []).length ? `<div style="display:flex;gap:6px;flex-wrap:wrap">${currentStep.items_required.map(it => `<span class="ti-badge">${escapeHtml(it)}</span>`).join("")}</div>` : ""}
          </div>

          <div class="ti-section-head">
            <div>
              <div class="ti-eyebrow" style="margin:0">🗺 ${isEn ? "Location screenshots and maps" : "Capturas de ubicación y mapas"} — <span style="color:var(--ti-gold)">${escapeHtml(currentStep.title || "")}</span></div>
            </div>
            <span class="ti-badge">${curRefs.length ? `${curRefs.length} ${isEn ? "references" : "referencias"}` : (isEn ? "Hideout / Trader step" : "Paso de Hideout / Comerciante")}</span>
          </div>
          ${curRefs.length ? `
            <div class="ti-ref-grid">
              ${curRefs.map(rf => `
                <div class="ti-ref-figure" data-zoom-src="${escapeHtml(rf.url)}" data-zoom-title="${escapeHtml(rf.caption || currentStep.title)}" data-zoom-sub="To the Light · ${escapeHtml(currentStep.title || "")}">
                  <div class="ti-ref-figure-head">
                    <span>${escapeHtml(isEn ? rf.kind : (rf.kind_es || rf.kind))}</span>
                    <span style="color:var(--ti-gold)">↗</span>
                  </div>
                  <div class="ti-ref-figure-img-wrap">
                    <img class="ti-ref-figure-img" src="${escapeHtml(rf.url)}" alt="${escapeHtml(rf.caption)}" loading="lazy" />
                    <span class="ti-ref-figure-zoom">⤢</span>
                  </div>
                  <div class="ti-ref-figure-cap">${escapeHtml(rf.caption)}</div>
                </div>
              `).join("")}
            </div>
          ` : `
            <div class="ti-subcard" style="padding:10px 14px;font-size:12.5px;color:var(--ti-text-muted)">
              ${isEn ? "This step takes place in Hideout or Traders — no raid map required." : "Este paso se completa en tu Hideout o con Comerciantes — no requiere mapa de incursión."}
            </div>
          `}
        </div>

        <!-- Lightkeeper Island Questline (17 post-unlock quests) -->
        ${lkQuests.length ? `
          <div class="ti-card">
            <div class="ti-section-head">
              <div>
                <div class="ti-eyebrow" style="margin:0">LIGHTKEEPER QUESTS (${lkQuests.length})</div>
                <h2 class="ti-section-title">${isEn ? "Island Questline" : "Misiones en la Isla"}</h2>
              </div>
              <span class="ti-badge green">${lkQuests.filter(x => x.is_completed).length} / ${lkQuests.length}</span>
            </div>
            <div class="ti-grid-3">
              ${lkQuests.map(q => `
                <div class="ti-card-surface ${q.is_completed ? "is-done" : ""}" style="padding:16px;gap:10px">
                  <div style="display:flex;align-items:flex-start;gap:12px">
                    <div class="ti-quest-thumb" style="width:76px;height:52px;cursor:pointer" data-lk-qopen="${q.id}">
                      <img src="${escapeHtml(q.thumb_url)}" alt="${escapeHtml(q.title)}" loading="lazy" onerror="this.onerror=null;this.src='/cache/avatars/lightkeeper.png'" />
                    </div>
                    <div style="flex:1;min-width:0;cursor:pointer" data-lk-qopen="${q.id}">
                      <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(q.trader_name)} · Nv.${q.level_req}</div>
                      <strong style="font-size:14.5px;color:var(--ti-text);line-height:1.25">${escapeHtml(q.title)}</strong>
                      <div style="font-size:11.5px;color:var(--ti-text-dim);margin-top:3px">${escapeHtml(q.maps_label || q.primary_map)}${q.pins_count ? ` · ${q.pins_count} pines` : ""}</div>
                    </div>
                    <button class="ti-check-btn ${q.is_completed ? "checked" : ""}" data-lk-q="${q.id}" type="button" title="${q.is_completed ? "Completada" : "Marcar completada"}">${window.TI.check}</button>
                  </div>
                  ${q.is_completed ? `<div style="font-size:11.5px;color:var(--ti-green);font-weight:700">✓ ${isEn ? "Completed" : "Completada"}</div>` : `<div style="font-size:11.5px;color:var(--ti-gold);cursor:pointer" data-lk-qopen="${q.id}">${isEn ? "Open guide →" : "Abrir guía →"}</div>`}
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}

        <!-- Exclusive Unlocks -->
        ${rewards.length ? `
          <div class="ti-card">
            <div class="ti-eyebrow" style="margin:0">EXCLUSIVE UNLOCKS</div>
            <div class="ti-grid-2">
              ${rewards.map(r => `
                <div class="ti-subcard" style="flex-direction:row;align-items:center;gap:14px">
                  <div class="ti-thumb-box olive" style="width:62px;height:62px"><img src="${escapeHtml(r.icon_url)}" alt="${escapeHtml(r.name)}" loading="lazy" onerror="this.onerror=null;this.src='/cache/avatars/lightkeeper.png'" /></div>
                  <div style="min-width:0;flex:1">
                    <strong style="font-size:14px;color:var(--ti-gold)">${escapeHtml(r.name)}</strong>
                    <div style="font-size:11.5px;color:var(--ti-text-dim)">${escapeHtml(r.source)}</div>
                    <div style="font-size:12.5px;color:var(--ti-text-soft);margin-top:3px">${escapeHtml(isEn ? r.effect_en : r.effect_es)}</div>
                  </div>
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}
      </div>
    `;

    container.querySelector("#lk-back-story")?.addEventListener("click", () => window.switchTab?.("story_quests"));
    container.querySelector("#lk-go-quests")?.addEventListener("click", () => window.switchTab?.("quests"));
    container.querySelector("#lk-scroll-ttl")?.addEventListener("click", () => {
      container.querySelector("#lk-ttl-section")?.scrollIntoView({ behavior: "smooth" });
    });
    container.querySelector("#lk-go-traders")?.addEventListener("click", () => {
      window.switchTab?.("quests", { subtab: "traders" });
    });
    container.querySelectorAll("[data-zoom-src]").forEach(fig => fig.addEventListener("click", () => {
      window.openImageLightbox?.(fig.dataset.zoomSrc, fig.dataset.zoomTitle || "Lightkeeper", fig.dataset.zoomSub || "");
    }));
    container.querySelectorAll("[data-lk-chk]").forEach(btn => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const res = await window.pywebview.api.toggle_lightkeeper_step(btn.dataset.lkChk);
      if (res?.ok) {
        const st = steps.find(x => x.id === res.step_id);
        if (st) st.completed = res.completed;
        showToast(res.completed ? "✓ Paso completado" : "↩ Paso desmarcado");
        draw();
      }
    }));
    container.querySelectorAll("[data-lk-open]").forEach(row => row.addEventListener("click", (e) => {
      if (e.target.closest("[data-lk-chk]")) return;
      currentStepId = row.dataset.lkOpen;
      draw();
      container.querySelector("#lk-refs-card")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }));
    container.querySelectorAll("[data-lk-qopen]").forEach(el => el.addEventListener("click", () => {
      selectedLkQuestId = Number(el.dataset.lkQopen);
      draw();
    }));
    container.querySelectorAll("[data-lk-q]").forEach(btn => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const id = Number(btn.dataset.lkQ);
      const res = await window.pywebview.api.toggle_quest_synced(id);
      if (res?.ok) {
        const qt = lkQuests.find(x => x.id === id);
        if (qt) qt.is_completed = res.is_completed;
        if (res.command_center) window.renderCommandCenter?.(res.command_center);
        showToast(res.is_completed ? "✓ Misión Lightkeeper completada" : "↩ Misión desmarcada");
        draw();
      }
    }));
  }

  draw();
};
