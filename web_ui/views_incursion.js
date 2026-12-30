/* =====================================================================
   TarkovScope — Ubicaciones & Encuentros Estilo TarkovIndex 1:1:
   Mapas (Directorio 16:9 + Visor GPU Interactiva) &
   Bosses & Enemies (2-Col Cards con retrato 112x112 + Dossier Inline)
   ===================================================================== */

window.TTCViews = window.TTCViews || {};

/* ================= 1. MAPS ================= */
window.TTCViews.renderMapsView = async function (container) {
  const maps = await window.pywebview.api.get_maps_catalog();
  let activeMapKey = null;
  let mapSearch = "";
  const layers = { pmc: true, scav: true, boss: true, poi: true, user: true };
  let viewMode = "tactical";
  let zoom = 0.78, panX = 0, panY = 0;
  let stageAbort = null;

  function cleanupStageListeners() {
    if (stageAbort) { stageAbort.abort(); stageAbort = null; }
  }

  function renderDirectory() {
    cleanupStageListeners();
    const q = mapSearch.trim().toLowerCase();
    const filtered = maps.filter(m => !q || `${m.name} ${m.description || ""}`.toLowerCase().includes(q));

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">LOCATIONS / ${escapeHtml(String(window.TTC_GAME_MODE || "pvp").toUpperCase())}</div>
            <h1 class="ti-page-title">Maps</h1>
            <p class="ti-page-sub">Ubicaciones tácticas con extracciones PMC/Scav, llaves, spawns de bosses y tus marcadores guardados localmente.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-kpi-box" style="min-width:150px">
            <div class="ti-kpi-lbl">Mapas</div>
            <div class="ti-kpi-num">${maps.length}</div>
          </div>
        </div>
      </section>

      <div class="ti-panel" style="margin-bottom:16px">
        <input class="ti-input" id="maps-dir-search" value="${escapeHtml(mapSearch)}" placeholder="Buscar mapa por nombre o zona…" />
      </div>

      <div class="ti-grid-3">
        ${filtered.map(m => `
          <button class="ti-card-surface clickable" data-open-map="${escapeHtml(m.key)}" type="button" style="padding:0;overflow:hidden;gap:0">
            <div class="ti-map-banner-wrap">
              <img src="${escapeHtml(m.thumb_url || m.image_url)}" alt="${escapeHtml(m.name)}" loading="lazy" decoding="async" />
              <div class="ti-map-banner-scrim"></div>
              <div style="position:absolute;left:14px;right:14px;bottom:10px;display:flex;align-items:center;justify-content:space-between;color:#e4e5df">
                <span style="display:inline-flex;align-items:center;gap:6px;font-size:17px;font-weight:800">${window.TI.mapPin} ${escapeHtml(m.name)}</span>
                <span style="color:#c2b28b">${window.TI.chevron}</span>
              </div>
            </div>
            <div style="padding:14px 16px;display:flex;flex-direction:column;gap:8px;flex:1">
              <p style="font-size:13px;color:var(--ti-text-dim);line-height:1.5;flex:1">${escapeHtml(m.description || "Mapa táctico interactivo con extracciones y bosses.")}</p>
              <div style="display:flex;align-items:center;justify-content:space-between;padding-top:10px;border-top:1px solid var(--ti-divider);font-size:12px;color:var(--ti-text-muted)">
                <span style="display:inline-flex;align-items:center;gap:5px">${window.TI.clock} ${escapeHtml(m.raid_duration)}</span>
                <span style="display:inline-flex;align-items:center;gap:5px">${window.TI.users} ${escapeHtml(m.players)}</span>
              </div>
            </div>
          </button>
        `).join("")}
      </div>
    `;

    const sInp = container.querySelector("#maps-dir-search");
    sInp?.addEventListener("input", (e) => {
      mapSearch = e.target.value;
      renderDirectory();
      const again = container.querySelector("#maps-dir-search");
      if (again) { again.focus(); again.setSelectionRange(mapSearch.length, mapSearch.length); }
    });
    container.querySelectorAll("[data-open-map]").forEach(btn => {
      btn.addEventListener("click", () => {
        activeMapKey = btn.dataset.openMap;
        viewMode = "tactical";
        zoom = 0.78; panX = 0; panY = 0;
        renderViewer();
      });
    });
  }

  async function renderViewer() {
    cleanupStageListeners();
    container.innerHTML = `<div class="ti-panel" style="padding:32px;text-align:center;color:var(--ti-text-muted)">Cargando mapa…</div>`;
    const d = await window.pywebview.api.get_map_detail(activeMapKey);
    const hasIllustrated = Boolean(d.hd_illustrated_url);
    if (!hasIllustrated) viewMode = "tactical";
    const activeImageUrl = (viewMode === "illustrated" && hasIllustrated) ? d.hd_illustrated_url : d.image_url;
    const toPct = (v) => (typeof v !== "number" || Number.isNaN(v)) ? null : (v <= 1 ? v * 100 : v);

    const buildPins = () => {
      if (viewMode === "illustrated") return "";
      const pins = [];
      if (layers.pmc || layers.scav) {
        (d.extractions || []).forEach(ex => {
          const isScav = typeof ex.is_scav === "boolean"
            ? (ex.is_scav && !ex.is_pmc)
            : ((ex.faction || "").toLowerCase().includes("scav") && !(ex.faction || "").toLowerCase().includes("pmc"));
          if (isScav && !layers.scav) return;
          if (!isScav && !layers.pmc) return;
          const lx = toPct(typeof ex.x === "number" ? ex.x : ex.x_pct);
          const ly = toPct(typeof ex.y === "number" ? ex.y : ex.y_pct);
          if (lx === null || ly === null) return;
          pins.push(`<div class="map-pin ${isScav ? "scav" : "pmc"}" style="left:${lx.toFixed(2)}%;top:${ly.toFixed(2)}%" title="${escapeHtml(ex.req || ex.notes || ex.name)}">${escapeHtml(ex.name)}</div>`);
        });
      }
      if (layers.poi) {
        const mapPois = Array.isArray(d.pois_on_map) ? d.pois_on_map : (d.pois || []);
        const lockClusters = [];
        mapPois.forEach(p => {
          const lx = toPct(typeof p.x === "number" ? p.x : p.x_pct);
          const ly = toPct(typeof p.y === "number" ? p.y : p.y_pct);
          if (lx === null || ly === null) return;
          if (p.type !== "key") {
            pins.push(`<div class="map-pin poi" style="left:${lx.toFixed(2)}%;top:${ly.toFixed(2)}%" title="${escapeHtml(p.desc || p.name)}">${escapeHtml(p.name)}</div>`);
            return;
          }
          let cluster = lockClusters.find(c => Math.hypot(c.lx - lx, c.ly - ly) <= 0.65);
          if (!cluster) {
            cluster = { lx, ly, items: [] };
            lockClusters.push(cluster);
          }
          cluster.items.push(p);
        });
        lockClusters.forEach(c => {
          const labels = [];
          const seenLbl = new Set();
          const fullNames = [];
          const seenFull = new Set();
          const descs = [];
          const seenDesc = new Set();
          c.items.forEach(item => {
            const lbl = item.label || item.short_name || item.name || "Llave";
            if (!seenLbl.has(lbl)) { seenLbl.add(lbl); labels.push(lbl); }
            const fn = item.name || lbl;
            if (!seenFull.has(fn)) { seenFull.add(fn); fullNames.push(fn); }
            if (item.desc && !seenDesc.has(item.desc)) { seenDesc.add(item.desc); descs.push(item.desc); }
          });
          const shortText = labels.length <= 3
            ? labels.join(" / ")
            : `${labels.slice(0, 3).join(" / ")} +${labels.length - 3}`;
          const tip = `${fullNames.join(" · ")}${descs.length ? ` — ${descs.join(" / ")}` : ""}`;
          pins.push(`<div class="map-pin poi" style="left:${c.lx.toFixed(2)}%;top:${c.ly.toFixed(2)}%" title="${escapeHtml(tip)}">🔑 ${escapeHtml(shortText)}</div>`);
        });
      }
      if (layers.boss) {
        (d.bosses || []).forEach(b => {
          (b.spawns || []).forEach(sp => {
            const lx = toPct(typeof sp.x === "number" ? sp.x : sp.x_pct);
            const ly = toPct(typeof sp.y === "number" ? sp.y : sp.y_pct);
            if (lx === null || ly === null) return;
            const bShort = b.name.split(" (")[0];
            pins.push(`<div class="map-pin boss" style="left:${lx.toFixed(2)}%;top:${ly.toFixed(2)}%" title="${escapeHtml(b.name)}">${escapeHtml(bShort)}</div>`);
          });
        });
      }
      if (layers.user) {
        (d.markers || []).forEach(mk => {
          const lx = toPct(typeof mk.x_pct === "number" ? mk.x_pct : mk.x);
          const ly = toPct(typeof mk.y_pct === "number" ? mk.y_pct : mk.y);
          if (lx === null || ly === null) return;
          pins.push(`<div class="map-pin user" data-del-pin="${mk.id}" style="left:${lx.toFixed(2)}%;top:${ly.toFixed(2)}%" title="Click para eliminar">${escapeHtml(mk.title)}</div>`);
        });
      }
      return pins.join("");
    };

    container.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px">
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <button class="ti-return-btn" id="mv-back" type="button">← Todas las ubicaciones</button>
          <select class="ti-select" id="mv-jump" style="height:36px">
            ${maps.map(m => `<option value="${escapeHtml(m.key)}" ${m.key === activeMapKey ? "selected" : ""}>${escapeHtml(m.name)}</option>`).join("")}
          </select>
        </div>
        <button class="ti-btn-gold" id="mv-plan-route" type="button" style="height:36px">Planear ruta en Quest Planner →</button>
      </div>

      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">LOCATION · ${escapeHtml(d.raid_duration)} · ${escapeHtml(d.players)}</div>
            <h1 class="ti-page-title">${escapeHtml(d.name)}</h1>
            <p class="ti-page-sub">${escapeHtml(d.description || "")} · Clic derecho sobre el mapa para guardar un marcador.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-pill-row">
            ${hasIllustrated ? `
              <button class="ti-pill ${viewMode === "tactical" ? "active" : ""}" id="map-mode-tactical" type="button">🗺 Mapa 2D (Pines)</button>
              <button class="ti-pill ${viewMode === "illustrated" ? "active" : ""}" id="map-mode-illustrated" type="button">🎨 Mapa Ilustrado HD (Re3mr)</button>
            ` : ""}
            <button class="ti-pill ${layers.pmc ? "active" : ""}" data-layer="pmc" type="button">PMC extracts</button>
            <button class="ti-pill ${layers.scav ? "active" : ""}" data-layer="scav" type="button">Scav extracts</button>
            <button class="ti-pill ${layers.boss ? "active" : ""}" data-layer="boss" type="button">Bosses (${(d.bosses || []).length})</button>
            <button class="ti-pill ${layers.poi ? "active" : ""}" data-layer="poi" type="button">Llaves/POIs (${(d.pois || []).length})</button>
            <button class="ti-pill ${layers.user ? "active" : ""}" data-layer="user" type="button">Mis Pines (${(d.markers || []).length})</button>
          </div>
        </div>
      </section>

      <div class="ti-panel" style="padding:12px;margin-bottom:16px">
        <div class="map-stage" id="map-stage">
          <div class="map-controls">
            <button class="ti-btn-dark" id="map-zoom-in" type="button" style="height:32px" title="Acercar (+)">+</button>
            <button class="ti-btn-dark" id="map-zoom-out" type="button" style="height:32px" title="Alejar (-)">−</button>
            <span class="map-zoom-readout" id="map-zoom-readout">${Math.round(zoom * 100)}%</span>
            <button class="ti-btn-dark" id="map-zoom-reset" type="button" style="height:32px" title="Restablecer (0)">Reset</button>
            <button class="ti-btn-dark" id="map-lightbox-open" type="button" style="height:32px">Expandir</button>
          </div>
          <div class="map-transform" id="map-transform" style="position:relative;display:inline-block">
            <img src="${escapeHtml(activeImageUrl)}" alt="${escapeHtml(d.name)}" style="display:block;max-width:none;user-select:none" draggable="false" />
            <div id="map-pins-layer" style="position:absolute;inset:0;pointer-events:none">${buildPins()}</div>
          </div>
          <div id="map-pin-dialog" style="display:none;position:absolute;left:50%;top:16px;transform:translateX(-50%);z-index:20;background:var(--ti-card);border:1px solid var(--ti-gold);border-radius:10px;padding:10px 12px;gap:8px;align-items:center">
            <input class="ti-input" id="map-pin-title" placeholder="Nombre del pin personal…" style="width:220px;height:32px" />
            <button class="ti-btn-gold" id="map-pin-save" type="button" style="height:32px">Guardar</button>
            <button class="ti-btn-dark" id="map-pin-cancel" type="button" style="height:32px">✕</button>
          </div>
        </div>
      </div>

      <div class="ti-grid-2">
        <div class="ti-panel">
          <div class="ti-eyebrow" style="color:var(--ti-green);margin-bottom:0">EXTRACCIONES (${(d.extractions || []).length})</div>
          <div style="display:flex;flex-direction:column;gap:6px;max-height:260px;overflow-y:auto">
            ${(d.extractions || []).map(ex => `<div style="font-size:13px;color:var(--ti-text-soft)"><strong>${escapeHtml(ex.name)}</strong> <span style="color:var(--ti-gold)">[${escapeHtml(ex.faction || "PMC")}]</span> ${(ex.req || ex.notes) ? `<span style="color:var(--ti-text-dim)">— ${escapeHtml(ex.req || ex.notes)}</span>` : ""}</div>`).join("") || "<span style='color:var(--ti-text-muted)'>Sin datos</span>"}
          </div>
        </div>
        <div class="ti-panel">
          <div class="ti-eyebrow" style="color:var(--ti-blue);margin-bottom:0">BOSSES Y POIs</div>
          <div style="display:flex;flex-direction:column;gap:6px;max-height:260px;overflow-y:auto">
            ${(d.bosses || []).map(b => `<div style="font-size:13px;color:var(--ti-gold)"><strong>${escapeHtml(b.name)}</strong> — PvP ${escapeHtml(b.pvp_chance)} · PvE ${escapeHtml(b.pve_chance)}${b.seasonal_chance ? ` · Seasonal ${escapeHtml(b.seasonal_chance)}` : ""}</div>`).join("")}
            ${(() => {
              const grouped = [];
              const byKey = new Map();
              (d.pois || []).forEach(p => {
                const name = p.name || "POI";
                const desc = p.desc || "";
                const k = p.type === "key" ? `key::${name}` : `poi::${name}::${desc}`;
                if (!byKey.has(k)) {
                  const rec = { name, desc, isKey: p.type === "key", count: 1 };
                  byKey.set(k, rec);
                  grouped.push(rec);
                } else {
                  byKey.get(k).count += 1;
                }
              });
              return grouped.map(g => {
                const badge = g.count > 1 ? ` <span style="color:var(--ti-gold);font-weight:700">(×${g.count})</span>` : "";
                const icon = g.isKey ? "🔑 " : "";
                return `<div style="font-size:13px;color:var(--ti-text-soft)"><strong>${icon}${escapeHtml(g.name)}</strong>${badge} ${g.desc ? `<span style="color:var(--ti-text-dim)">— ${escapeHtml(g.desc)}</span>` : ""}</div>`;
              }).join("");
            })()}
          </div>
        </div>
      </div>
    `;

    container.querySelector("#mv-back")?.addEventListener("click", () => { activeMapKey = null; renderDirectory(); });
    container.querySelector("#mv-jump")?.addEventListener("change", (e) => { activeMapKey = e.target.value; zoom = 0.78; panX = 0; panY = 0; renderViewer(); });
    container.querySelector("#mv-plan-route")?.addEventListener("click", () => {
      window.switchTab?.("raid_planner", { subtab: "route", preloadedRoute: { mapKey: activeMapKey, taskNames: [], caption: d.name } });
    });

    const stage = container.querySelector("#map-stage");
    const tf = container.querySelector("#map-transform");
    const readout = container.querySelector("#map-zoom-readout");
    stageAbort = new AbortController();
    const sig = stageAbort.signal;

    const pz = window.TTCKit?.attachSmartPanZoom
      ? window.TTCKit.attachSmartPanZoom(stage, tf, {
          initialZoom: zoom,
          initialPanX: panX,
          initialPanY: panY,
          minZoom: 0.25,
          maxZoom: 3.8,
          signal: sig,
          onZoomChange: (nz) => {
            zoom = nz;
            if (readout) readout.textContent = `${Math.round(nz * 100)}%`;
          },
        })
      : null;
    if (!pz) {
      tf.style.transform = `translate(${panX}px, ${panY}px) scale(${zoom})`;
    }

    window.addEventListener("keydown", (e) => {
      if (e.target.closest("input,textarea,select")) return;
      if (document.querySelector(".modal-backdrop.open")) return;
      if (e.key === "+" || e.key === "=") pz?.zoomIn?.();
      else if (e.key === "-") pz?.zoomOut?.();
      else if (e.key === "0") pz?.reset?.(viewMode === "illustrated" ? 0.45 : 0.78, true);
    }, { signal: sig });

    let pendingPin = null;
    const pinDlg = container.querySelector("#map-pin-dialog");
    const pinIn = container.querySelector("#map-pin-title");
    stage.addEventListener("contextmenu", (e) => {
      e.preventDefault();
      const rect = tf.querySelector("img").getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      pendingPin = {
        xPct: Math.max(0.02, Math.min(0.98, (e.clientX - rect.left) / rect.width)),
        yPct: Math.max(0.02, Math.min(0.98, (e.clientY - rect.top) / rect.height)),
      };
      pinDlg.style.display = "flex";
      pinIn.value = "";
      pinIn.focus();
    }, { signal: sig });

    const savePin = async () => {
      const title = (pinIn.value || "").trim();
      if (!pendingPin || !title) { pinDlg.style.display = "none"; return; }
      await window.pywebview.api.add_map_marker(activeMapKey, pendingPin.xPct, pendingPin.yPct, title, "Pin", "#c2b28b");
      pendingPin = null; pinDlg.style.display = "none";
      showToast(`✓ Pin "${title}" guardado`);
      renderViewer();
    };
    container.querySelector("#map-pin-save")?.addEventListener("click", savePin);
    container.querySelector("#map-pin-cancel")?.addEventListener("click", () => { pendingPin = null; pinDlg.style.display = "none"; });
    pinIn?.addEventListener("keydown", (e) => { if (e.key === "Enter") savePin(); if (e.key === "Escape") { pendingPin = null; pinDlg.style.display = "none"; } });

    container.querySelectorAll("[data-del-pin]").forEach(el => {
      el.style.pointerEvents = "auto";
      el.addEventListener("click", async (e) => {
        e.stopPropagation();
        await window.pywebview.api.delete_map_marker(activeMapKey, Number(el.dataset.delPin));
        showToast("✓ Pin eliminado");
        renderViewer();
      });
    });

    container.querySelector("#map-zoom-in").addEventListener("click", () => pz?.zoomIn?.());
    container.querySelector("#map-zoom-out").addEventListener("click", () => pz?.zoomOut?.());
    container.querySelector("#map-zoom-reset").addEventListener("click", () => { panX = 0; panY = 0; pz?.reset?.(viewMode === "illustrated" ? 0.45 : 0.78, true); });
    container.querySelector("#map-lightbox-open").addEventListener("click", () => window.openImageLightbox?.(activeImageUrl, d.name, `${d.raid_duration} · ${d.players}`, buildPins()));
    container.querySelector("#map-mode-tactical")?.addEventListener("click", () => { if (viewMode !== "tactical") { viewMode = "tactical"; zoom = 0.78; panX = 0; panY = 0; renderViewer(); } });
    container.querySelector("#map-mode-illustrated")?.addEventListener("click", () => { if (viewMode !== "illustrated") { viewMode = "illustrated"; zoom = 0.45; panX = 0; panY = 0; renderViewer(); } });
    container.querySelectorAll("[data-layer]").forEach(btn => btn.addEventListener("click", () => { layers[btn.dataset.layer] = !layers[btn.dataset.layer]; renderViewer(); }));
  }

  renderDirectory();
};

/* ================= 2. BOSSES & ENEMIES ================= */
function _formatFollowersSummary(followers) {
  if (!followers) return "Sin escolta fija.";
  if (typeof followers === "string") return followers;
  const cnt = Number(followers.count || 0);
  const name = followers.name || "Escoltas";
  if (cnt > 0) return `${cnt}× ${name}`;
  return name;
}

function _formatFollowersDetail(followers) {
  if (!followers) return "Sin escolta fija.";
  if (typeof followers === "string") return followers;
  const parts = [_formatFollowersSummary(followers)];
  if (followers.gear) parts.push(`Equipo: ${followers.gear}`);
  if (followers.behavior) parts.push(`Comportamiento: ${followers.behavior}`);
  return parts.join(" · ");
}

function _renderTacticsHtml(tactics) {
  if (!tactics) return "<span style='color:var(--ti-text-muted)'>Sin notas tácticas.</span>";
  if (Array.isArray(tactics)) {
    return `<ul style="margin:4px 0 0 18px;line-height:1.55">${tactics.map(t => `<li>${escapeHtml(t)}</li>`).join("")}</ul>`;
  }
  return escapeHtml(String(tactics));
}

function _resolveBossContextualRate(boss, mapFilter, mode, timeFilter) {
  const matrix = boss.spawn_matrix || {};
  const targetMaps = (mapFilter && mapFilter !== "Todos" && matrix[mapFilter])
    ? [mapFilter]
    : (boss.maps || []).filter(m => matrix[m]);

  if (!targetMaps.length) {
    const fallback = mode === "pve"
      ? boss.pve_chance
      : (mode === "seasonal" ? (boss.seasonal_chance || boss.pvp_chance) : boss.pvp_chance);
    return { label: fallback || "—", varies: false, nightOnly: false, activeNumeric: parseFloat(String(fallback || "0")) || 0 };
  }

  const entries = targetMaps.map(m => matrix[m]?.[mode] || matrix[m]?.pvp).filter(Boolean);
  const varies = entries.some(e => e.varies_day_night);
  const nightOnly = entries.length > 0 && entries.every(e => e.night_only);

  if (timeFilter === "day") {
    const uniq = Array.from(new Set(entries.map(e => e.day)));
    const lbl = uniq.join(" / ");
    const maxN = Math.max(...entries.map(e => parseFloat(String(e.day).replace(",", ".")) || 0));
    return { label: lbl, varies, nightOnly, activeNumeric: maxN };
  }
  if (timeFilter === "night") {
    const uniq = Array.from(new Set(entries.map(e => e.night)));
    const lbl = uniq.join(" / ");
    const maxN = Math.max(...entries.map(e => parseFloat(String(e.night).replace(",", ".")) || 0));
    return { label: lbl, varies, nightOnly, activeNumeric: maxN };
  }

  if (targetMaps.length === 1) {
    const e = entries[0];
    const lbl = e.varies_day_night
      ? (e.night_only ? `🌙 ${e.night} (Noche)` : `☀️ ${e.day} / 🌙 ${e.night}`)
      : e.summary;
    const maxN = Math.max(parseFloat(e.day) || 0, parseFloat(e.night) || 0);
    return { label: lbl, varies: e.varies_day_night, nightOnly: e.night_only, activeNumeric: maxN };
  }

  const summary = mode === "pve"
    ? boss.pve_chance
    : (mode === "seasonal" ? (boss.seasonal_chance || boss.pvp_chance) : boss.pvp_chance);
  const maxN = Math.max(...entries.flatMap(e => [parseFloat(e.day) || 0, parseFloat(e.night) || 0]));
  return { label: summary, varies, nightOnly, activeNumeric: maxN };
}

function _formatCompactRate(boss, mapFilter, modeKey, timeFilter) {
  const raw = _resolveBossContextualRate(boss, mapFilter, modeKey, timeFilter).label;
  let txt = String(raw || "—").trim();
  const dn = txt.match(/(\d+%)\s*\(D[ií]a\)\s*\/\s*(\d+%)\s*\(Noche\)/i);
  if (dn) return `☀️${dn[1].replace("%", "")} / 🌙${dn[2]}`;
  if (/inactivo/i.test(txt)) return "0%";
  txt = txt.replace(/\s*\(Noche\)/gi, "").replace(/\s*\(Night Factory\)/gi, "").replace(/\s*\(GZ 21\+ Noche\)/gi, "");
  txt = txt.replace(/🌙\s*/g, "").replace(/\s*–\s*/g, "–").trim();
  if (timeFilter === "all" && boss.id === "cultists") return `🌙 ${txt}`;
  return txt;
}

window.TTCViews.renderBossesView = async function (container) {
  if (window._bossClockInterval) {
    clearInterval(window._bossClockInterval);
    window._bossClockInterval = null;
  }

  let data = await window.pywebview.api.get_bosses_data();
  const initialMode = String(window.TTC_GAME_MODE || data.active_mode || "pvp").toLowerCase();
  let mode = ["pvp", "pve", "seasonal"].includes(initialMode) ? initialMode : "pvp";
  let timeFilter = "all"; // "all" | "day" | "night"
  let subtab = "bosses";
  let selectedBossId = null;
  let selectedMapIdx = 0;
  let bSearch = "", bMapFilter = "Todos", bCat = "all", bOnlyPositive = false;

  const bossCategory = (b) => {
    const id = String(b.id || "").toLowerCase();
    const nm = String(b.name || "").toLowerCase();
    if (id.includes("goon") || id === "knight" || id === "big_pipe" || id === "birdeye" || nm.includes("goons")) return "goons";
    if (id.includes("cultist") || id.includes("zryachiy") || id.includes("partisan") || id.includes("wedge") || id.includes("btr")) return "special";
    return "boss";
  };

  function startBossClockTick() {
    if (window._bossClockInterval) {
      clearInterval(window._bossClockInterval);
      window._bossClockInterval = null;
    }
    const updateClockDom = () => {
      const bar = container.querySelector("#bs-cultist-clock-bar");
      if (!bar || !document.body.contains(bar)) {
        if (window._bossClockInterval) {
          clearInterval(window._bossClockInterval);
          window._bossClockInterval = null;
        }
        return;
      }
      const clk = window.computeTarkovRaidClock ? window.computeTarkovRaidClock(Date.now()) : null;
      if (!clk) return;
      const isEn = window.TTC_LANG === "en";
      const s1 = bar.querySelector("#bs-clk-left");
      const s2 = bar.querySelector("#bs-clk-right");
      const statusEl = bar.querySelector("#bs-clk-cultist-status");
      if (s1) {
        s1.classList.toggle("is-night", clk.leftIsNight);
        s1.innerHTML = `<span class="ti-clock-slot-lbl">${isEn ? "Slot 1" : "Horario 1"}</span><strong>${clk.leftIsNight ? "🌙" : "☀️"} ${escapeHtml(clk.leftTime)}</strong><span class="ti-badge ${clk.leftIsNight ? "gold" : ""}">${clk.leftIsNight ? (isEn ? "NIGHT" : "NOCHE") : (isEn ? "DAY" : "DÍA")}</span>`;
      }
      if (s2) {
        s2.classList.toggle("is-night", clk.rightIsNight);
        s2.innerHTML = `<span class="ti-clock-slot-lbl">${isEn ? "Slot 2" : "Horario 2"}</span><strong>${clk.rightIsNight ? "🌙" : "☀️"} ${escapeHtml(clk.rightTime)}</strong><span class="ti-badge ${clk.rightIsNight ? "gold" : ""}">${clk.rightIsNight ? (isEn ? "NIGHT" : "NOCHE") : (isEn ? "DAY" : "DÍA")}</span>`;
      }
      if (statusEl) {
        bar.classList.toggle("is-cultist-active", clk.cultistsActive);
        if (clk.cultistsActive) {
          const slotName = clk.activeSlot === "left"
            ? (isEn ? `Slot 1 (${clk.leftShort})` : `Horario 1 (${clk.leftShort})`)
            : (isEn ? `Slot 2 (${clk.rightShort})` : `Horario 2 (${clk.rightShort})`);
          statusEl.innerHTML = isEn
            ? `<strong style="color:var(--ti-green)">🕯️ CULTISTS ACTIVE</strong> in ${escapeHtml(slotName)} (22:00–07:00) · <strong>${escapeHtml(clk.nextChangeLabel)}</strong> left`
            : `<strong style="color:var(--ti-green)">🕯️ CULTISTAS ACTIVOS</strong> en ${escapeHtml(slotName)} (22:00–07:00) · Quedan <strong>${escapeHtml(clk.nextChangeLabel)}</strong>`;
        } else {
          statusEl.innerHTML = isEn
            ? `<strong style="color:var(--ti-text-muted)">⏳ CULTISTS INACTIVE</strong> · Next window in <strong>${escapeHtml(clk.nextChangeLabel)}</strong> · Night Factory is always 03:00`
            : `<strong style="color:var(--ti-text-muted)">⏳ CULTISTAS INACTIVOS</strong> · Próxima ventana en <strong>${escapeHtml(clk.nextChangeLabel)}</strong> · Night Factory siempre 03:00`;
        }
      }
    };
    updateClockDom();
    window._bossClockInterval = setInterval(updateClockDom, 1000);
  }

  function render() {
    const isEn = window.TTC_LANG === "en";
    const modeLabel = mode === "seasonal" ? "Seasonal" : mode.toUpperCase();
    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><circle cx="12" cy="10" r="6"/><path d="M9 15v4M15 15v4M9 10h.01M15 10h.01M10 19h4"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">LOCATIONS / BOSSES &amp; ENEMIES · ${escapeHtml(modeLabel)}</div>
            <h1 class="ti-page-title">Bosses &amp; Enemies</h1>
            <p class="ti-page-sub">${isEn
              ? "Spawn rates across PvP, PvE & Seasonal, Day/Night variations, live Tarkov Cultist clock and exact spawn radars."
              : "Tasas de spawn en PvP, PvE y Seasonal, variaciones Día/Noche, reloj en vivo de Cultistas y radares de aparición."}</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end">
            <div class="ti-seg-tabs">
              <button class="ti-seg-btn ${subtab === "bosses" ? "active" : ""}" id="bs-tab-bosses" type="button">Bosses (${data.bosses.length})</button>
              <button class="ti-seg-btn ${subtab === "factions" ? "active" : ""}" id="bs-tab-factions" type="button">${isEn ? "Enemy factions" : "Facciones IA"} (${data.factions.length})</button>
            </div>
            <button class="ti-btn-dark" id="bs-sync-live" type="button">Sync eftboss.com</button>
          </div>
        </div>
      </section>
      <div id="bosses-body"></div>
    `;

    container.querySelector("#bs-tab-bosses").addEventListener("click", () => { subtab = "bosses"; selectedBossId = null; render(); });
    container.querySelector("#bs-tab-factions").addEventListener("click", () => { subtab = "factions"; render(); });
    container.querySelector("#bs-sync-live").addEventListener("click", async (e) => {
      e.currentTarget.textContent = "Sincronizando…";
      const res = await window.pywebview.api.sync_boss_spawns_live();
      if (res?.data) data = res.data;
      showToast(res?.ok ? "✓ Tasas sincronizadas desde eftboss.com" : "Usando datos offline");
      render();
    });

    const body = container.querySelector("#bosses-body");
    if (subtab === "factions") {
      if (window._bossClockInterval) { clearInterval(window._bossClockInterval); window._bossClockInterval = null; }
      body.innerHTML = `<div class="ti-grid-2">${data.factions.map(f => `
        <div class="ti-panel">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
            <div>
              <strong style="font-size:17px;color:var(--ti-gold)">${escapeHtml(f.name)}</strong>
              <div style="font-size:12.5px;color:var(--ti-text-muted)">${escapeHtml(isEn ? (f.subtitle_en || f.subtitle_es) : (f.subtitle_es || f.subtitle_en) || "")}</div>
            </div>
            <span class="ti-badge gold">${escapeHtml(f.danger_level || "ALTA")}</span>
          </div>
          <div style="font-size:12.5px;color:var(--ti-blue)">Mapas: ${escapeHtml((f.maps || []).join(" · "))}</div>
          <div class="ti-subcard" style="font-size:12.5px;color:var(--ti-text-soft)"><strong>Aggro:</strong> ${escapeHtml(isEn ? (f.aggro_rules_en || f.aggro_rules_es) : (f.aggro_rules_es || f.aggro_rules_en) || "")}</div>
          <div class="ti-subcard" style="font-size:12.5px;color:var(--ti-text-soft)"><strong>Activación:</strong> ${escapeHtml(isEn ? (f.spawn_triggers_en || f.spawn_triggers_es) : (f.spawn_triggers_es || f.spawn_triggers_en) || "")}</div>
          <div class="ti-subcard" style="font-size:12.5px;color:var(--ti-green)">
            <strong>Guía de farmeo:</strong>
            <ul style="margin:4px 0 0 18px;line-height:1.5">${((isEn ? f.farming_guide_steps_en : f.farming_guide_steps_es) || f.farming_guide_steps_es || []).map(s => `<li>${escapeHtml(s)}</li>`).join("")}</ul>
          </div>
          <div style="font-size:12px;color:var(--ti-gold)">Top Loot: ${escapeHtml((f.top_loot || []).join(" · "))}</div>
        </div>
      `).join("")}</div>`;
      return;
    }

    if (selectedBossId !== null) {
      if (window._bossClockInterval) { clearInterval(window._bossClockInterval); window._bossClockInterval = null; }
      const boss = data.bosses.find(b => b.id === selectedBossId) || data.bosses[0];
      const bossMaps = boss.maps || [];
      if (selectedMapIdx >= bossMaps.length) selectedMapIdx = 0;
      const activeMapName = bossMaps[selectedMapIdx] || "";
      const activeMapKey = boss.map_keys?.[selectedMapIdx] || "customs";
      const rawMapSpawns = boss.map_spawns || {};
      const spawnsHere = rawMapSpawns[activeMapName] || rawMapSpawns[activeMapKey] ||
        Object.entries(rawMapSpawns).find(([k]) => k.toLowerCase() === activeMapName.toLowerCase())?.[1] || [];
      const rateInfo = _resolveBossContextualRate(boss, activeMapName, mode, "all");
      const matrix = boss.spawn_matrix || {};
      const hpParts = Object.entries(boss.hp_breakdown || {}).map(([k, v]) => `
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">${escapeHtml(k)}</div><div class="ti-kpi-num">${v}</div></div>
      `).join("");

      const formatCell = (cell) => {
        if (!cell) return "—";
        if (cell.night_only) return `🌙 ${cell.night} <span style="color:var(--ti-text-dim);font-size:11px">(${cell.window || "Noche"})</span>`;
        if (cell.varies_day_night) return `☀️ ${cell.day} · 🌙 ${cell.night}`;
        return cell.summary;
      };

      body.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px;flex-wrap:wrap">
          <button class="ti-return-btn" id="bd-back" type="button">← ${isEn ? "All Bosses" : "Todos los Bosses"}</button>
          <div class="ti-seg-tabs">
            <button class="ti-seg-btn ${mode === "pvp" ? "active" : ""}" id="bd-pvp" type="button">PvP (${escapeHtml(boss.pvp_chance)})</button>
            <button class="ti-seg-btn ${mode === "pve" ? "active" : ""}" id="bd-pve" type="button">PvE (${escapeHtml(boss.pve_chance)})</button>
            <button class="ti-seg-btn ${mode === "seasonal" ? "active" : ""}" id="bd-seasonal" type="button">Seasonal (${escapeHtml(boss.seasonal_chance || boss.pvp_chance)})</button>
          </div>
        </div>

        <div class="ti-panel" style="margin-bottom:16px">
          <div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap">
            <div class="ti-thumb-box olive" style="width:112px;height:112px;padding:3px">
              <img src="${escapeHtml(boss.avatar_url)}" alt="${escapeHtml(boss.name)}" />
            </div>
            <div style="flex:1;min-width:220px">
              <div class="ti-eyebrow">ENCOUNTER / ${escapeHtml(bossMaps.join(" · "))}</div>
              <h2 style="font-size:26px;font-weight:900;color:var(--ti-text)">${escapeHtml(boss.name)}</h2>
              <div style="color:var(--ti-text-muted);font-size:13px;margin-top:4px">${escapeHtml(_formatFollowersDetail(boss.followers))}</div>
              <div style="color:var(--ti-text-muted);font-size:13px;margin-top:4px">Spawn ${escapeHtml(activeMapName)} (${escapeHtml(modeLabel)}): <strong style="color:var(--ti-green)">${escapeHtml(rateInfo.label)}</strong></div>
            </div>
            <div class="ti-kpi-box">
              <div class="ti-kpi-lbl">Total Health</div>
              <div class="ti-kpi-num" style="color:var(--ti-red)">${boss.total_hp} HP</div>
            </div>
          </div>
          <div class="ti-grid-4" style="margin-top:6px">${hpParts}</div>
        </div>

        <div class="ti-panel" style="margin-bottom:16px">
          <div class="ti-eyebrow" style="margin-bottom:2px">${isEn ? "SPAWN CHANCES BY MAP, MODE & TIME OF DAY" : "PROBABILIDADES POR MAPA, MODO Y HORARIO (DÍA / NOCHE)"}</div>
          <div style="overflow-x:auto">
            <table class="ti-scaling-table">
              <thead>
                <tr>
                  <th>${isEn ? "Map" : "Mapa"}</th>
                  <th class="${mode === "pvp" ? "is-col-active" : ""}">PvP</th>
                  <th class="${mode === "pve" ? "is-col-active" : ""}">PvE</th>
                  <th class="${mode === "seasonal" ? "is-col-active" : ""}">Seasonal</th>
                </tr>
              </thead>
              <tbody>
                ${bossMaps.map(mn => {
                  const rowM = matrix[mn] || {};
                  return `
                    <tr>
                      <td style="font-weight:700;color:var(--ti-text)">${escapeHtml(mn)}</td>
                      <td class="${mode === "pvp" ? "is-col-active" : ""}">${formatCell(rowM.pvp)}</td>
                      <td class="${mode === "pve" ? "is-col-active" : ""}">${formatCell(rowM.pve)}</td>
                      <td class="${mode === "seasonal" ? "is-col-active" : ""}">${formatCell(rowM.seasonal)}</td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        </div>

        <div class="ti-grid-2" style="margin-bottom:16px">
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin-bottom:0">ARMAMENTO Y LOOT</div>
            <div style="font-size:13px;color:var(--ti-text-soft);line-height:1.6">
              <strong>Armas:</strong> ${escapeHtml((boss.weapons || []).join(", "))}<br><br>
              <strong>Loot notable:</strong> ${escapeHtml((boss.notable_loot || []).join(" · "))}
            </div>
          </div>
          <div class="ti-panel">
            <div class="ti-eyebrow" style="color:var(--ti-green);margin-bottom:0">TÁCTICAS</div>
            <div style="font-size:13px;color:var(--ti-text-soft);line-height:1.6">${_renderTacticsHtml(boss.tactics)}</div>
          </div>
        </div>

        <div class="ti-panel">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
            <div class="ti-eyebrow" style="margin:0">WHERE TO FIND — ${escapeHtml(activeMapName)} (${spawnsHere.length} ${spawnsHere.length === 1 ? "zona" : "zonas"})</div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
              <div class="ti-pill-row">
                ${bossMaps.map((mn, i) => `<button class="ti-pill ${i === selectedMapIdx ? "active" : ""}" data-bmap="${i}" type="button">${escapeHtml(mn)}</button>`).join("")}
              </div>
              <button class="ti-btn-dark" id="bs-zoom-map" type="button" style="height:32px">Ampliar Radar</button>
            </div>
          </div>
          <img id="bs-radar-img" src="${escapeHtml((boss.map_spawn_urls || {})[activeMapName] || `/cache/maps/${activeMapKey}.png`)}" alt="${escapeHtml(activeMapName)}" style="width:100%;max-height:500px;object-fit:contain;border-radius:8px;background:var(--ti-inset);cursor:zoom-in" />
          ${spawnsHere.length ? spawnsHere.map((sp, i) => `
            <div class="ti-subcard" style="padding:10px 14px">
              <strong style="color:var(--ti-gold);font-size:13px">#${i + 1} ${escapeHtml(sp.zone || sp.name || "")}</strong>
              ${sp.details ? `<div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(sp.details)}</div>` : ""}
            </div>
          `).join("") : `<div style="font-size:12.5px;color:var(--ti-text-muted)">Patrulla dinámica en ${escapeHtml(activeMapName)}.</div>`}
        </div>
      `;

      let currentRadarUrl = (boss.map_spawn_urls || {})[activeMapName] || `/cache/maps/${activeMapKey}.png`;
      if (!(boss.map_spawn_urls || {})[activeMapName] && activeMapName) {
        window.pywebview.api.get_boss_spawn_map_url(boss.id, activeMapName).then(res => {
          if (res?.url) {
            boss.map_spawn_urls = boss.map_spawn_urls || {};
            boss.map_spawn_urls[activeMapName] = res.url;
            currentRadarUrl = res.url;
            const imgEl = body.querySelector("#bs-radar-img");
            if (imgEl) imgEl.src = res.url;
          }
        });
      }
      body.querySelector("#bd-back")?.addEventListener("click", () => { selectedBossId = null; render(); });
      body.querySelector("#bd-pvp")?.addEventListener("click", () => { mode = "pvp"; render(); });
      body.querySelector("#bd-pve")?.addEventListener("click", () => { mode = "pve"; render(); });
      body.querySelector("#bd-seasonal")?.addEventListener("click", () => { mode = "seasonal"; render(); });
      body.querySelectorAll("[data-bmap]").forEach(btn => btn.addEventListener("click", () => { selectedMapIdx = Number(btn.dataset.bmap); render(); }));
      const openZoom = () => window.openImageLightbox?.(currentRadarUrl, `${boss.name} (${activeMapName})`, `${spawnsHere.length} zona(s)`);
      body.querySelector("#bs-zoom-map")?.addEventListener("click", openZoom);
      body.querySelector("#bs-radar-img")?.addEventListener("click", openZoom);
      return;
    }

    const allMaps = Array.from(new Set(data.bosses.flatMap(b => b.maps || []))).sort();
    const q = bSearch.trim().toLowerCase();
    const visibleBosses = data.bosses.filter(b => {
      if (bCat !== "all" && bossCategory(b) !== bCat) return false;
      if (bMapFilter !== "Todos" && !(b.maps || []).includes(bMapFilter)) return false;
      const ctxRate = _resolveBossContextualRate(b, bMapFilter, mode, timeFilter);
      if (bOnlyPositive && ctxRate.activeNumeric <= 0) return false;
      if (q && !`${b.name} ${(b.maps || []).join(" ")} ${_formatFollowersSummary(b.followers)}`.toLowerCase().includes(q)) return false;
      return true;
    });

    body.innerHTML = `
      <div class="ti-boss-clock-bar" id="bs-cultist-clock-bar">
        <div class="ti-clock-slots-row">
          <div class="ti-clock-slot" id="bs-clk-left"></div>
          <div class="ti-clock-slot" id="bs-clk-right"></div>
        </div>
        <div class="ti-clock-status-wrap">
          <div id="bs-clk-cultist-status" style="font-size:13px;color:var(--ti-text-soft)"></div>
          <button class="ti-btn-dark" id="bs-jump-cultists" type="button" style="height:28px;padding:0 10px;font-size:11.5px">${isEn ? "Open Cultists ›" : "Ver Cultistas ›"}</button>
        </div>
      </div>

      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="bs-search" value="${escapeHtml(bSearch)}" placeholder="${isEn ? "Search boss, escort or location…" : "Buscar boss, escolta o ubicación…"}" style="flex:1;min-width:200px" />
          <select class="ti-select" id="bs-map-filter">
            <option value="Todos">${isEn ? "All locations" : "Todas las ubicaciones"}</option>
            ${allMaps.map(m => `<option value="${escapeHtml(m)}" ${m === bMapFilter ? "selected" : ""}>${escapeHtml(m)}</option>`).join("")}
          </select>
          <div class="ti-seg-tabs">
            <button class="ti-seg-btn ${mode === "pvp" ? "active" : ""}" id="bs-mode-pvp" type="button">PvP</button>
            <button class="ti-seg-btn ${mode === "pve" ? "active" : ""}" id="bs-mode-pve" type="button">PvE</button>
            <button class="ti-seg-btn ${mode === "seasonal" ? "active" : ""}" id="bs-mode-seasonal" type="button">Seasonal</button>
          </div>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
          <div class="ti-pill-row">
            <button class="ti-pill ${bCat === "all" ? "active" : ""}" data-bcat="all" type="button">${isEn ? "All" : "Todos"}</button>
            <button class="ti-pill ${bCat === "boss" ? "active" : ""}" data-bcat="boss" type="button">Bosses</button>
            <button class="ti-pill ${bCat === "goons" ? "active" : ""}" data-bcat="goons" type="button">Goons</button>
            <button class="ti-pill ${bCat === "special" ? "active" : ""}" data-bcat="special" type="button">${isEn ? "Special encounters" : "Especiales"}</button>
            <button class="ti-pill ${bOnlyPositive ? "active" : ""}" id="bs-pos-only" type="button">Spawn &gt; 0%</button>
          </div>
          <div class="ti-pill-row">
            <button class="ti-pill ${timeFilter === "all" ? "active" : ""}" data-time="all" type="button">${isEn ? "All hours" : "⏱️ Todos"}</button>
            <button class="ti-pill ${timeFilter === "day" ? "active" : ""}" data-time="day" type="button">☀️ ${isEn ? "Day" : "Día"}</button>
            <button class="ti-pill ${timeFilter === "night" ? "active" : ""}" data-time="night" type="button">🌙 ${isEn ? "Night" : "Noche"}</button>
          </div>
        </div>
      </div>

      <div class="ti-grid-2">
        ${visibleBosses.map(b => {
          const ctxRate = _resolveBossContextualRate(b, bMapFilter, mode, timeFilter);
          const pvpR = _formatCompactRate(b, bMapFilter, "pvp", timeFilter);
          const pveR = _formatCompactRate(b, bMapFilter, "pve", timeFilter);
          const seaR = _formatCompactRate(b, bMapFilter, "seasonal", timeFilter);
          const catLbl = bossCategory(b).toUpperCase();
          const mapShort = (b.maps || []).slice(0, 2).join(", ") + ((b.maps || []).length > 2 ? ` +${b.maps.length - 2}` : "");
          return `
            <button class="ti-card-surface clickable ti-boss-card" data-open-boss="${escapeHtml(b.id)}" type="button">
              <div class="ti-boss-avatar">
                <img src="${escapeHtml(b.avatar_url)}" alt="${escapeHtml(b.name)}" loading="lazy" />
              </div>
              <div class="ti-boss-card-body">
                <div class="ti-boss-top-row">
                  <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
                    <span class="ti-eyebrow" style="margin:0">${escapeHtml(catLbl)}</span>
                    ${ctxRate.nightOnly
                      ? `<span class="ti-badge" style="border-color:var(--ti-blue);color:var(--ti-blue)">🌙 22–07h</span>`
                      : (ctxRate.varies ? `<span class="ti-badge gold">☀️/🌙 Varía</span>` : "")}
                  </div>
                  <div style="display:flex;align-items:center;gap:8px;flex-shrink:0">
                    <span class="ti-badge">${b.total_hp} HP</span>
                    <span style="color:var(--ti-text-subtle)">${window.TI.chevron}</span>
                  </div>
                </div>

                <div>
                  <h2 class="ti-boss-name" title="${escapeHtml(b.name)}">${escapeHtml(b.name)}</h2>
                  <p class="ti-boss-sub" title="${escapeHtml(_formatFollowersSummary(b.followers))}">${escapeHtml(_formatFollowersSummary(b.followers))}</p>
                  <div class="ti-boss-sub" style="color:var(--ti-blue);margin-top:3px">📍 ${escapeHtml(mapShort)}</div>
                </div>

                <div class="ti-boss-rates-row">
                  <div class="ti-boss-rate-cell ${mode === "pvp" ? "is-active" : ""}">
                    <span class="ti-boss-rate-lbl">PvP</span>
                    <span class="ti-boss-rate-val">${escapeHtml(pvpR)}</span>
                  </div>
                  <div class="ti-boss-rate-cell ${mode === "pve" ? "is-active" : ""}">
                    <span class="ti-boss-rate-lbl">PvE</span>
                    <span class="ti-boss-rate-val">${escapeHtml(pveR)}</span>
                  </div>
                  <div class="ti-boss-rate-cell ${mode === "seasonal" ? "is-active" : ""}">
                    <span class="ti-boss-rate-lbl">Seasonal</span>
                    <span class="ti-boss-rate-val">${escapeHtml(seaR)}</span>
                  </div>
                </div>
              </div>
            </button>
          `;
        }).join("")}
      </div>
    `;

    startBossClockTick();

    const sInp = body.querySelector("#bs-search");
    sInp?.addEventListener("input", (e) => {
      bSearch = e.target.value; render();
      const again = body.querySelector("#bs-search");
      if (again) { again.focus(); again.setSelectionRange(bSearch.length, bSearch.length); }
    });
    body.querySelector("#bs-jump-cultists")?.addEventListener("click", () => { selectedBossId = "cultists"; selectedMapIdx = 0; render(); });
    body.querySelector("#bs-mode-pve")?.addEventListener("click", () => { mode = "pve"; render(); });
    body.querySelector("#bs-mode-pvp")?.addEventListener("click", () => { mode = "pvp"; render(); });
    body.querySelector("#bs-mode-seasonal")?.addEventListener("click", () => { mode = "seasonal"; render(); });
    body.querySelector("#bs-map-filter")?.addEventListener("change", (e) => { bMapFilter = e.target.value; render(); });
    body.querySelector("#bs-pos-only")?.addEventListener("click", () => { bOnlyPositive = !bOnlyPositive; render(); });
    body.querySelectorAll("[data-bcat]").forEach(btn => btn.addEventListener("click", () => { bCat = btn.dataset.bcat; render(); }));
    body.querySelectorAll("[data-time]").forEach(btn => btn.addEventListener("click", () => { timeFilter = btn.dataset.time; render(); }));
    body.querySelectorAll("[data-open-boss]").forEach(btn => btn.addEventListener("click", () => { selectedBossId = btn.dataset.openBoss; selectedMapIdx = 0; render(); }));
  }

  render();
};
