/* =====================================================================
   TarkovScope — Combate Estilo TarkovIndex 1:1:
   Weapons (todas las 110 armas), Weapon Builder, Ammunition (3 barras),
   Armour (clases 1-6 + placas/cascos) & Ammo vs Armour (STK + Tabla)
   ===================================================================== */

window.TTCViews = window.TTCViews || {};

function _ammoStatBarsHtml(a) {
  const dmg = Number(a?.damage || 0);
  const pen = Number(a?.penetration_power || 0);
  const arm = Number(a?.armor_damage || 0);
  const dmgPct = Math.min(100, Math.max(2, Math.round((dmg / 160) * 100)));
  const penPct = Math.min(100, Math.max(2, Math.round((pen / 70) * 100)));
  const armPct = Math.min(100, Math.max(2, Math.round(arm)));
  return `
    <div class="ti-stat-bars">
      <div class="ti-stat-bar-row">
        <span>Damage</span>
        <div class="ti-stat-bar-track"><div class="ti-stat-bar-fill gold" style="width:${dmgPct}%"></div></div>
        <strong style="text-align:right;font-family:var(--font-mono);color:var(--ti-gold-text)">${dmg}</strong>
      </div>
      <div class="ti-stat-bar-row">
        <span>Penetration</span>
        <div class="ti-stat-bar-track"><div class="ti-stat-bar-fill green" style="width:${penPct}%"></div></div>
        <strong style="text-align:right;font-family:var(--font-mono);color:var(--ti-green-bright)">${pen}</strong>
      </div>
      <div class="ti-stat-bar-row">
        <span>Armour damage</span>
        <div class="ti-stat-bar-track"><div class="ti-stat-bar-fill blue" style="width:${armPct}%"></div></div>
        <strong style="text-align:right;font-family:var(--font-mono);color:var(--ti-blue)">${arm}%</strong>
      </div>
    </div>
  `;
}

function _ammoTierStripHtml(a) {
  return `
    <div class="ti-tier-strip">
      ${[1, 2, 3, 4, 5, 6].map(c => {
        const v = a?.tiers?.[String(c)] ?? 0;
        return `<div class="ti-tier-item"><span>C${c}</span><span class="ti-tier-cell t${v}">${v}</span></div>`;
      }).join("")}
    </div>
  `;
}

/* ================= 1. WEAPONS (110 ARMAS + DETALLE) ================= */
window.TTCViews.renderWeaponsView = async function (container) {
  const data = await window.pywebview.api.get_weapons_arsenal();
  const weapons = (data.all_weapons && data.all_weapons.length) ? data.all_weapons : (data.arsenal || []);
  let selectedId = null;
  let search = "";
  let caliber = "Todos";
  let category = "Todas";
  let limit = 36;

  function renderDetail(wp) {
    container.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px">
        <button class="ti-return-btn" id="wp-back" type="button">← Todas las armas</button>
        ${wp.is_moddable ? `<button class="ti-btn-gold" id="wp-open-builder" type="button">Abrir en Weapon Builder →</button>` : ""}
      </div>

      <section class="ti-page-hero">
        <div class="ti-page-hero-left" style="align-items:center">
          <div class="ti-thumb-wide" style="width:min(230px,100%);height:104px;flex-shrink:0">
            <img src="${escapeHtml(wp.image_url)}" alt="${escapeHtml(wp.name)}" onerror="this.style.display='none'" />
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">WEAPONS / ${escapeHtml(wp.category || "")} · ${escapeHtml(wp.caliber || "")}</div>
            <h1 class="ti-page-title">${escapeHtml(wp.name)}</h1>
            <p class="ti-page-sub">${wp.rpm || "—"} RPM · Ergonomía base ${wp.base_ergo ?? "—"} · Peso ${wp.weight_kg ?? "—"} kg</p>
          </div>
        </div>
      </section>

      <div class="ti-grid-4" style="margin-bottom:16px">
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Fire rate</div><div class="ti-kpi-num">${wp.rpm || "—"} RPM</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Ergonomics</div><div class="ti-kpi-num green">${wp.base_ergo ?? "—"}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Recoil V / H</div><div class="ti-kpi-num blue">${wp.base_recoil_v ?? "—"} / ${wp.base_recoil_h ?? "—"}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Peso base</div><div class="ti-kpi-num">${wp.weight_kg ?? "—"} kg</div></div>
      </div>

      ${(wp.meta_build?.length || wp.budget_build?.length) ? `
        <div class="ti-grid-2" style="margin-bottom:16px">
          <div class="ti-panel">
            <div class="ti-eyebrow" style="margin-bottom:0">META BUILD</div>
            <ul style="margin:0 0 0 18px;color:var(--ti-text-soft);line-height:1.65;font-size:13px">${(wp.meta_build || []).map(x => `<li>${escapeHtml(x)}</li>`).join("") || "<li>Configurable en Weapon Builder.</li>"}</ul>
          </div>
          <div class="ti-panel">
            <div class="ti-eyebrow" style="color:var(--ti-green);margin-bottom:0">BUDGET BUILD (LL2/LL3)</div>
            <ul style="margin:0 0 0 18px;color:var(--ti-text-soft);line-height:1.65;font-size:13px">${(wp.budget_build || []).map(x => `<li>${escapeHtml(x)}</li>`).join("") || "<li>Configurable en Weapon Builder.</li>"}</ul>
          </div>
        </div>
      ` : ""}

      ${wp.notes ? `
        <div class="ti-panel">
          <div class="ti-eyebrow" style="color:var(--ti-blue);margin-bottom:0">ANÁLISIS TÁCTICO</div>
          <div style="font-size:13.5px;color:var(--ti-text-soft);line-height:1.6">${escapeHtml(wp.notes)}</div>
        </div>
      ` : ""}
    `;

    container.querySelector("#wp-back")?.addEventListener("click", () => { selectedId = null; renderList(); });
    container.querySelector("#wp-open-builder")?.addEventListener("click", () => {
      window.switchTab?.("weapons", { subtab: "builder", weaponId: wp.id });
    });
  }

  function renderList() {
    if (selectedId) {
      const found = weapons.find(w => w.id === selectedId);
      if (found) { renderDetail(found); return; }
      selectedId = null;
    }

    const calibers = ["Todos", ...new Set(weapons.map(w => w.caliber).filter(Boolean))];
    const categories = ["Todas", ...new Set(weapons.map(w => w.category).filter(Boolean))];

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><circle cx="12" cy="12" r="9"/><path d="M12 3v4M12 17v4M3 12h4M17 12h4"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ITEMS &amp; COMBAT / WEAPONS</div>
            <h1 class="ti-page-title">Weapons</h1>
            <p class="ti-page-sub">${weapons.length} armas con calibre, cadencia de disparo, ergonomía base y acceso al Weapon Builder.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-seg-tabs">
            <button class="ti-seg-btn active" type="button">Weapons</button>
            <button class="ti-seg-btn" id="wp-go-builder" type="button">Weapon Builder</button>
            <button class="ti-seg-btn" id="wp-go-ammo" type="button">Ammunition</button>
          </div>
        </div>
      </section>

      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="wp-q" value="${escapeHtml(search)}" placeholder="Buscar arma (M4A1, AK-74N, Spear, HK 416, MP7…)" style="flex:1;min-width:220px" />
          <select class="ti-select" id="wp-cat">${categories.map(c => `<option value="${escapeHtml(c)}" ${c === category ? "selected" : ""}>${escapeHtml(c)}</option>`).join("")}</select>
          <select class="ti-select" id="wp-cal">${calibers.map(c => `<option value="${escapeHtml(c)}" ${c === caliber ? "selected" : ""}>${escapeHtml(c)}</option>`).join("")}</select>
          <span id="wp-count" style="font-size:12px;color:var(--ti-text-dim)">${weapons.length} armas</span>
        </div>
      </div>

      <div id="wp-grid-wrap"></div>
    `;

    function drawCards() {
      const q = search.trim().toLowerCase();
      const filtered = weapons.filter(w =>
        (category === "Todas" || w.category === category)
        && (caliber === "Todos" || w.caliber === caliber)
        && (!q || `${w.name} ${w.caliber} ${w.category}`.toLowerCase().includes(q))
      );
      const cntEl = container.querySelector("#wp-count");
      if (cntEl) cntEl.textContent = `${filtered.length} armas`;

      const shown = filtered.slice(0, limit);
      const wrap = container.querySelector("#wp-grid-wrap");
      wrap.innerHTML = `
        <div class="ti-grid-3">
          ${shown.map(w => `
            <button class="ti-subcard clickable" data-open-wp="${escapeHtml(w.id)}" type="button" style="padding:16px;gap:12px">
              <div class="ti-thumb-wide">
                <img src="${escapeHtml(w.image_url)}" alt="${escapeHtml(w.name)}" loading="lazy" onerror="this.style.visibility='hidden'" />
              </div>
              <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px">
                <div style="min-width:0">
                  <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(w.caliber || w.category || "")}</div>
                  <div style="font-size:15px;font-weight:700;color:var(--ti-text);margin-top:2px;line-height:1.3">${escapeHtml(w.name)}</div>
                </div>
                <span style="color:var(--ti-text-subtle)">${window.TI.chevron}</span>
              </div>
              <div style="margin-top:auto;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) auto;gap:8px;align-items:end;padding-top:10px;border-top:1px solid var(--ti-divider)">
                <div>
                  <div style="font-size:11px;color:var(--ti-text-dim)">Fire rate</div>
                  <div style="font-size:13.5px;font-weight:700;font-family:var(--font-mono);color:var(--ti-gold-text)">${w.rpm || "—"} RPM</div>
                </div>
                <div>
                  <div style="font-size:11px;color:var(--ti-text-dim)">Ergonomics</div>
                  <div style="font-size:13.5px;font-weight:700;font-family:var(--font-mono);color:var(--ti-green-bright)">${w.base_ergo ?? "—"}</div>
                </div>
                <span class="wb-slot-explore-btn" data-inspect-wp="${escapeHtml(w.id)}" role="button" tabindex="0" title="Vista rápida en panel lateral">Inspector</span>
              </div>
            </button>
          `).join("")}
        </div>
        ${filtered.length > limit ? `<div style="margin-top:16px;text-align:center"><button class="ti-btn-dark" id="wp-more" type="button">Mostrar más (${filtered.length - limit} restantes)</button></div>` : ""}
      `;

      wrap.querySelectorAll("[data-inspect-wp]").forEach(btn => {
        btn.addEventListener("click", (e) => {
          e.stopPropagation();
          const wp = weapons.find(x => x.id === btn.dataset.inspectWp);
          if (!wp || !window.TTCKit?.openDrawer) return;
          window.TTCKit.openDrawer({
            eyebrow: `WEAPONS / ${wp.category || ""} · ${wp.caliber || ""}`,
            title: wp.name,
            subtitle: `${wp.rpm || "—"} RPM · Ergo ${wp.base_ergo ?? "—"} · ${wp.weight_kg ?? "—"} kg`,
            badge: wp.is_moddable ? `<span class="ti-badge gold">Moddable</span>` : "",
            html: `
              <div class="ti-thumb-wide" style="width:100%;height:124px"><img src="${escapeHtml(wp.image_url)}" alt="${escapeHtml(wp.name)}" onerror="this.style.display='none'" /></div>
              <div class="ti-grid-2">
                <div class="ti-kpi-box"><div class="ti-kpi-lbl">Fire rate</div><div class="ti-kpi-num">${wp.rpm || "—"} RPM</div></div>
                <div class="ti-kpi-box"><div class="ti-kpi-lbl">Ergonomics</div><div class="ti-kpi-num green">${wp.base_ergo ?? "—"}</div></div>
                <div class="ti-kpi-box"><div class="ti-kpi-lbl">Recoil V / H</div><div class="ti-kpi-num blue">${wp.base_recoil_v ?? "—"} / ${wp.base_recoil_h ?? "—"}</div></div>
                <div class="ti-kpi-box"><div class="ti-kpi-lbl">Peso base</div><div class="ti-kpi-num">${wp.weight_kg ?? "—"} kg</div></div>
              </div>
              ${wp.notes ? `<div class="ti-subcard"><div class="ti-eyebrow" style="margin:0;color:var(--ti-blue)">ANÁLISIS TÁCTICO</div><div style="font-size:12.8px;color:var(--ti-text-soft);line-height:1.55">${escapeHtml(wp.notes)}</div></div>` : ""}
              ${(wp.meta_build || []).length ? `<div class="ti-subcard"><div class="ti-eyebrow" style="margin:0">META BUILD</div><ul style="margin:0 0 0 18px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.55">${wp.meta_build.map(x => `<li>${escapeHtml(x)}</li>`).join("")}</ul></div>` : ""}
            `,
            actionsHtml: `
              <button class="ti-btn-dark" id="dr-wp-full" type="button">Ver detalle completo</button>
              ${wp.is_moddable ? `<button class="ti-btn-gold" id="dr-wp-builder" type="button">Abrir en Weapon Builder →</button>` : ""}
            `,
            onMount: (panel, close) => {
              panel.querySelector("#dr-wp-full")?.addEventListener("click", () => { close(); selectedId = wp.id; renderDetail(wp); });
              panel.querySelector("#dr-wp-builder")?.addEventListener("click", () => { close(); window.switchTab?.("weapons", { subtab: "builder", weaponId: wp.id }); });
            },
          });
        });
      });
      wrap.querySelectorAll("[data-open-wp]").forEach(btn => {
        btn.addEventListener("click", () => { selectedId = btn.dataset.openWp; renderDetail(weapons.find(x => x.id === selectedId)); });
      });
      wrap.querySelector("#wp-more")?.addEventListener("click", () => { limit += 36; drawCards(); });
    }

    container.querySelector("#wp-go-builder")?.addEventListener("click", () => window.switchTab?.("weapons", { subtab: "builder" }));
    container.querySelector("#wp-go-ammo")?.addEventListener("click", () => window.switchTab?.("ballistics", { subtab: "matrix" }));
    container.querySelector("#wp-q")?.addEventListener("input", (e) => { search = e.target.value; limit = 36; drawCards(); });
    container.querySelector("#wp-cat")?.addEventListener("change", (e) => { category = e.target.value; limit = 36; drawCards(); });
    container.querySelector("#wp-cal")?.addEventListener("change", (e) => { caliber = e.target.value; limit = 36; drawCards(); });

    drawCards();
  }

  renderList();
};

/* ================= 2. WEAPON BUILDER ================= */
window.TTCViews.renderWeaponBuilderView = async function (container, initialWeaponId = "") {
  const modCatalog = await window.pywebview.api.get_modding_catalog();
  let wbWeaponId = (initialWeaponId && modCatalog.weapons.some(w => w.id === initialWeaponId))
    ? initialWeaponId
    : (modCatalog.weapons[0]?.id || "");
  let wbSlots = {};
  let wbSearch = "";
  let wbImportOpen = false;
  const slotCache = {};

  async function render() {
    const curWpn = modCatalog.weapons.find(w => w.id === wbWeaponId) || modCatalog.weapons[0];
    if (curWpn && !Object.keys(wbSlots).length && curWpn.default_slots) {
      wbSlots = { ...curWpn.default_slots };
    }
    const calc = await window.pywebview.api.calculate_weapon_build(wbWeaponId, wbSlots);
    const st = calc.stats || {};
    const supported = new Set(curWpn?.supported_slots || []);
    const allSlots = Array.isArray(modCatalog.slots)
      ? modCatalog.slots
      : Object.entries(modCatalog.slots || {}).map(([key, label]) => ({ key, label }));
    const visibleSlots = supported.size ? allSlots.filter(s => supported.has(s.key)) : allSlots;
    const presetNames = Object.keys(curWpn?.presets || {});

    if (!slotCache[wbWeaponId]) {
      slotCache[wbWeaponId] = await Promise.all(visibleSlots.map(async (slotObj) => ({
        slotObj,
        opts: (await window.pywebview.api.get_weapon_slot_options(wbWeaponId, slotObj.key)) || [],
      })));
    }
    const resolvedSlots = slotCache[wbWeaponId];
    const wasSearchFocused = document.activeElement?.id === "wb-part-search";
    const caret = wasSearchFocused ? document.activeElement.selectionStart : null;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 9h6v6H9z"/></svg>
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ITEMS &amp; COMBAT / WEAPON BUILDER</div>
            <h1 class="ti-page-title">Weapon Builder</h1>
            <p class="ti-page-sub">${modCatalog.weapons.length} armas modificables · Cálculo en vivo de retroceso, ergonomía, peso y costo por comerciante.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <div class="ti-kpi-box" style="min-width:190px">
            <div class="ti-kpi-lbl">Total build cost</div>
            <div class="ti-kpi-num">${(st.total_cost_rubles || 0).toLocaleString("es-AR")} ₽</div>
            <div class="ti-kpi-sub">${st.final_weight_kg ?? "—"} kg</div>
          </div>
        </div>
      </section>

      <div class="ti-panel" style="margin-bottom:16px;gap:12px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <select class="ti-select" id="wb-weapon-sel" style="min-width:240px">
            ${modCatalog.weapons.map(w => `<option value="${escapeHtml(w.id)}" ${w.id === wbWeaponId ? "selected" : ""}>${escapeHtml(w.name)} (${escapeHtml(w.caliber || "")})</option>`).join("")}
          </select>
          <input class="ti-input" id="wb-part-search" value="${escapeHtml(wbSearch)}" placeholder="Filtrar piezas (Razor, Zenit, SureFire…)" style="flex:1;min-width:200px" />
          <button class="ti-btn-gold" id="wb-opt-recoil" type="button" style="height:36px">Meta Recoil</button>
          <button class="ti-btn-dark" id="wb-opt-ergo" type="button">CQC Ergo</button>
          <button class="ti-btn-dark" id="wb-opt-budget" type="button">Budget LL2</button>
          <button class="ti-btn-dark" id="wb-reset-stock" type="button">Stock</button>
          <button class="ti-btn-dark" id="wb-copy-b64" type="button">Copiar código</button>
          <button class="ti-btn-dark ${wbImportOpen ? "active" : ""}" id="wb-import-b64" type="button">Importar</button>
          <button class="ti-btn-dark" id="wb-copy-shop" type="button">Lista compras</button>
        </div>

        ${wbImportOpen ? `
          <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:10px;border-radius:8px;background:var(--ti-inset);border:1px solid var(--ti-border-strong)">
            <input class="ti-input" id="wb-import-input" placeholder="Pega un código TTCBUILD:... aquí" style="flex:1;min-width:240px;height:34px" />
            <button class="ti-btn-gold" id="wb-import-apply" type="button" style="height:34px">Aplicar</button>
            <button class="ti-btn-dark" id="wb-import-cancel" type="button" style="height:34px">Cancelar</button>
          </div>
        ` : ""}

        ${presetNames.length ? `
          <div class="ti-pill-row">
            <span style="font-size:12px;color:var(--ti-text-muted);font-weight:700">Presets:</span>
            ${presetNames.map(pn => `<button class="ti-pill" data-preset="${escapeHtml(pn)}" type="button">${escapeHtml(pn)}</button>`).join("")}
          </div>
        ` : ""}
      </div>

      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap">
          <div class="ti-thumb-wide" style="width:min(240px,100%);height:100px;flex-shrink:0">
            <img src="${escapeHtml(curWpn?.image_url || "")}" alt="${escapeHtml(curWpn?.name || "")}" onerror="this.style.display='none'" />
          </div>
          <div class="ti-grid-4" style="flex:1;min-width:min(280px,100%)">
            <div class="ti-kpi-box">
              <div class="ti-kpi-lbl">Vertical recoil</div>
              <div class="ti-kpi-num"><span id="wb-kpi-rv">${st.final_recoil_v ?? "—"}</span><span class="wb-kpi-delta" id="wb-d-rv"></span></div>
              <div class="ti-kpi-sub" style="color:var(--ti-green)">${(st.effective_recoil_reduction_pct ?? st.recoil_reduction_pct ?? 0)}%${(st.recoil_reduction_pct ?? 0) < (st.effective_recoil_reduction_pct ?? st.recoil_reduction_pct ?? 0) ? " (máx)" : ""} vs stock</div>
            </div>
            <div class="ti-kpi-box">
              <div class="ti-kpi-lbl">Horizontal recoil</div>
              <div class="ti-kpi-num"><span id="wb-kpi-rh">${st.final_recoil_h ?? "—"}</span><span class="wb-kpi-delta" id="wb-d-rh"></span></div>
              <div class="ti-kpi-sub">${escapeHtml(curWpn?.caliber || "")}</div>
            </div>
            <div class="ti-kpi-box">
              <div class="ti-kpi-lbl">Ergonomics</div>
              <div class="ti-kpi-num green"><span id="wb-kpi-ergo">${st.final_ergo ?? "—"}</span><span class="wb-kpi-delta" id="wb-d-ergo"></span></div>
              <div class="ti-kpi-sub">${(st.ergo_delta_total ?? 0) >= 0 ? "+" : ""}${st.ergo_delta_total ?? 0} delta</div>
            </div>
            <div class="ti-kpi-box">
              <div class="ti-kpi-lbl">Peso / Costo</div>
              <div class="ti-kpi-num blue"><span id="wb-kpi-wt">${st.final_weight_kg ?? "—"}</span> kg<span class="wb-kpi-delta" id="wb-d-wt"></span></div>
              <div class="ti-kpi-sub"><span id="wb-kpi-cost">${(st.total_cost_rubles || 0).toLocaleString("es-AR")}</span> ₽</div>
            </div>
          </div>
        </div>
      </div>

      <div class="ti-grid-3" id="wb-slots-grid"></div>
    `;

    const applyPreviewDelta = (curOpt, candOpt) => {
      const dRv = container.querySelector("#wb-d-rv");
      const dRh = container.querySelector("#wb-d-rh");
      const dErgo = container.querySelector("#wb-d-ergo");
      const dWt = container.querySelector("#wb-d-wt");
      if (!candOpt || !curOpt || candOpt.id === curOpt.id) {
        [dRv, dRh, dErgo, dWt].forEach(el => { if (el) { el.textContent = ""; el.className = "wb-kpi-delta"; } });
        return;
      }
      const baseRv = Number(curWpn?.base_recoil_v || st.final_recoil_v || 100);
      const baseRh = Number(curWpn?.base_recoil_h || st.final_recoil_h || 200);
      const recDiffPct = Number(candOpt.recoil_pct_delta || 0) - Number(curOpt.recoil_pct_delta || 0);
      const rvDelta = Math.round((baseRv * recDiffPct) / 100);
      const rhDelta = Math.round((baseRh * recDiffPct) / 100);
      const ergoDelta = Number(candOpt.ergo_delta || 0) - Number(curOpt.ergo_delta || 0);
      const wtDelta = Number(candOpt.weight_kg || 0) - Number(curOpt.weight_kg || 0);
      const setD = (el, val, invertGood = false, suffix = "") => {
        if (!el || !val) { if (el) { el.textContent = ""; el.className = "wb-kpi-delta"; } return; }
        const good = invertGood ? val < 0 : val > 0;
        el.textContent = `${val > 0 ? "+" : ""}${val}${suffix}`;
        el.className = `wb-kpi-delta ${good ? "pos" : "neg"}`;
      };
      setD(dRv, rvDelta, true);
      setD(dRh, rhDelta, true);
      setD(dErgo, ergoDelta, false);
      setD(dWt, Number(wtDelta.toFixed(2)), true, "");
    };

    const grid = container.querySelector("#wb-slots-grid");
    const qPart = wbSearch.trim().toLowerCase();
    for (const { slotObj, opts } of resolvedSlots) {
      if (!opts.length) continue;
      const sk = slotObj.key;
      const selectedId = wbSlots[sk] || "none";
      const filteredOpts = qPart
        ? opts.filter(o => o.id === "none" || o.id === selectedId || `${o.name} ${o.trader}`.toLowerCase().includes(qPart))
        : opts;
      const curOpt = opts.find(o => o.id === selectedId) || opts[0];
      const card = document.createElement("div");
      card.className = "ti-subcard";
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
          <div class="ti-eyebrow" style="margin:0">${escapeHtml(slotObj.label || sk)}</div>
          <div style="display:flex;align-items:center;gap:6px">
            <span style="font-size:11px;color:var(--ti-text-dim)">${Math.max(0, filteredOpts.length - 1)}/${Math.max(0, opts.length - 1)}</span>
            <button class="wb-slot-explore-btn" data-explore-slot="${escapeHtml(sk)}" type="button" title="Explorar piezas con preview de deltas">Explorar</button>
          </div>
        </div>
        <select class="ti-select" data-slot="${escapeHtml(sk)}" style="width:100%;min-width:0;height:34px">
          ${filteredOpts.map(o => {
            const rec = Number(o.recoil_pct_delta || 0);
            const ergo = Number(o.ergo_delta || 0);
            const price = Number(o.price_rubles || 0);
            const meta = o.id === "none" ? "" : ` (${rec > 0 ? "+" : ""}${rec}% · ${ergo >= 0 ? "+" : ""}${ergo}E · ${price.toLocaleString("es-AR")} ₽)`;
            return `<option value="${escapeHtml(o.id)}" ${selectedId === o.id ? "selected" : ""}>${escapeHtml(o.name)}${meta}</option>`;
          }).join("")}
        </select>
        ${curOpt && curOpt.id !== "none" ? `
          <div style="display:flex;align-items:center;gap:10px;font-size:12px;color:var(--ti-text-muted)">
            ${curOpt.image_url ? `<div class="ti-thumb-box" style="width:46px;height:46px;padding:3px"><img src="${escapeHtml(curOpt.image_url)}" alt="${escapeHtml(curOpt.name || "Accesorio")}" decoding="async" onerror="this.style.display='none'" /></div>` : ""}
            <div style="flex:1;min-width:0">
              <div style="color:var(--ti-gold);font-weight:700">${(!curOpt.trader || curOpt.trader === "—") ? "Flea Market" : `${escapeHtml(curOpt.trader)} LL${curOpt.loyalty_level || 1}`} · ${(curOpt.price_rubles || 0).toLocaleString("es-AR")} ₽</div>
              <div>Recoil <strong style="color:${(curOpt.recoil_pct_delta || 0) <= 0 ? "var(--ti-green)" : "var(--ti-red)"}">${curOpt.recoil_pct_delta || 0}%</strong> · Ergo <strong style="color:${(curOpt.ergo_delta || 0) >= 0 ? "var(--ti-green)" : "var(--ti-red)"}">${(curOpt.ergo_delta || 0) >= 0 ? "+" : ""}${curOpt.ergo_delta || 0}</strong></div>
            </div>
          </div>
        ` : `<div style="font-size:12px;color:var(--ti-text-subtle)">Sin accesorio equipado.</div>`}
      `;
      card.querySelector("select").addEventListener("change", (e) => { wbSlots[sk] = e.target.value || "none"; render(); });
      card.querySelector("[data-explore-slot]")?.addEventListener("click", () => {
        if (!window.TTCKit?.openDrawer) return;
        const drawParts = (panel, close, filterTxt = "") => {
          const fq = filterTxt.trim().toLowerCase();
          const list = opts.filter(o => !fq || o.id === "none" || `${o.name} ${o.trader}`.toLowerCase().includes(fq));
          const host = panel.querySelector("#wb-dr-list");
          if (!host) return;
          host.innerHTML = list.map(o => {
            const isSel = o.id === selectedId;
            const rec = Number(o.recoil_pct_delta || 0);
            const ergo = Number(o.ergo_delta || 0);
            const diffRec = rec - Number(curOpt?.recoil_pct_delta || 0);
            const diffErgo = ergo - Number(curOpt?.ergo_delta || 0);
            return `
              <button class="wb-drawer-part ${isSel ? "is-selected" : ""}" data-pick-part="${escapeHtml(o.id)}" type="button">
                ${o.image_url ? `<div class="ti-thumb-box" style="width:44px;height:44px;padding:3px;flex-shrink:0"><img src="${escapeHtml(o.image_url)}" alt="${escapeHtml(o.name)}" onerror="this.style.display='none'" /></div>` : `<div class="ti-thumb-box" style="width:44px;height:44px;flex-shrink:0;font-size:10px;color:var(--ti-text-dim)">—</div>`}
                <div style="flex:1;min-width:0">
                  <div style="font-size:13px;font-weight:700;color:var(--ti-text)">${escapeHtml(o.name)} ${isSel ? `<span class="ti-badge gold">Equipada</span>` : ""}</div>
                  <div style="font-size:11.5px;color:var(--ti-text-muted)">${o.id === "none" ? "Quitar accesorio de esta ranura" : `${(!o.trader || o.trader === "—") ? "Flea Market" : `${escapeHtml(o.trader)} LL${o.loyalty_level || 1}`} · ${(o.price_rubles || 0).toLocaleString("es-AR")} ₽`}</div>
                </div>
                ${o.id !== "none" ? `
                  <div style="text-align:right;font-family:var(--font-mono);font-size:11px;flex-shrink:0">
                    <div style="color:${diffRec <= 0 ? "var(--ti-green)" : "var(--ti-red)"}">R ${rec > 0 ? "+" : ""}${rec}%</div>
                    <div style="color:${diffErgo >= 0 ? "var(--ti-green)" : "var(--ti-red)"}">E ${ergo >= 0 ? "+" : ""}${ergo}</div>
                  </div>
                ` : ""}
              </button>
            `;
          }).join("");
          host.querySelectorAll("[data-pick-part]").forEach(btn => {
            const cand = opts.find(o => o.id === btn.dataset.pickPart);
            btn.addEventListener("mouseenter", () => applyPreviewDelta(curOpt, cand));
            btn.addEventListener("mouseleave", () => applyPreviewDelta(curOpt, null));
            btn.addEventListener("click", () => {
              applyPreviewDelta(curOpt, null);
              wbSlots[sk] = btn.dataset.pickPart || "none";
              close();
              render();
              showToast(`✓ ${cand?.name || "Accesorio"} equipado`);
            });
          });
        };
        window.TTCKit.openDrawer({
          eyebrow: `${curWpn?.name || ""} / ${slotObj.label || sk}`,
          title: `Piezas compatibles (${Math.max(0, opts.length - 1)})`,
          subtitle: "Pasá el mouse sobre una pieza para ver el delta estimado en los KPIs.",
          html: `
            <input class="ti-input" id="wb-dr-search" placeholder="Buscar accesorio o trader…" style="height:36px" />
            <div id="wb-dr-list" style="display:flex;flex-direction:column;gap:7px"></div>
          `,
          onMount: (panel, close) => {
            drawParts(panel, close, "");
            const inp = panel.querySelector("#wb-dr-search");
            inp?.focus();
            inp?.addEventListener("input", (e) => drawParts(panel, close, e.target.value));
          },
        });
      });
      grid.appendChild(card);
    }

    container.querySelector("#wb-weapon-sel")?.addEventListener("change", (e) => {
      wbWeaponId = e.target.value;
      const nw = modCatalog.weapons.find(w => w.id === wbWeaponId);
      wbSlots = nw?.default_slots ? { ...nw.default_slots } : {};
      render();
    });
    const partEl = container.querySelector("#wb-part-search");
    if (partEl) {
      if (wasSearchFocused) { partEl.focus(); if (caret !== null) partEl.setSelectionRange(caret, caret); }
      partEl.addEventListener("input", (e) => {
        wbSearch = e.target.value;
        clearTimeout(partEl._t);
        partEl._t = setTimeout(() => render(), 150);
      });
    }
    if (wbImportOpen && !wasSearchFocused) {
      container.querySelector("#wb-import-input")?.focus();
    }
    container.querySelector("#wb-reset-stock")?.addEventListener("click", () => { wbSlots = curWpn?.default_slots ? { ...curWpn.default_slots } : {}; render(); showToast("✓ Stock restaurado"); });
    container.querySelectorAll("[data-preset]").forEach(btn => btn.addEventListener("click", () => {
      const pn = btn.dataset.preset;
      if (curWpn?.presets?.[pn]) { wbSlots = { ...curWpn.presets[pn] }; render(); showToast(`✓ Preset "${pn}" aplicado`); }
    }));
    container.querySelector("#wb-opt-recoil")?.addEventListener("click", async () => { const r = await window.pywebview.api.auto_optimize_weapon(wbWeaponId, "meta_recoil", 4); wbSlots = r.slots || {}; render(); showToast("✓ Meta Recoil aplicado"); });
    container.querySelector("#wb-opt-ergo")?.addEventListener("click", async () => { const r = await window.pywebview.api.auto_optimize_weapon(wbWeaponId, "max_ergo", 4); wbSlots = r.slots || {}; render(); showToast("✓ CQC Ergo aplicado"); });
    container.querySelector("#wb-opt-budget")?.addEventListener("click", async () => { const r = await window.pywebview.api.auto_optimize_weapon(wbWeaponId, "budget", 2); wbSlots = r.slots || {}; render(); showToast("✓ Budget LL2 aplicado"); });
    container.querySelector("#wb-copy-b64")?.addEventListener("click", () => { navigator.clipboard?.writeText(calc.base64_code || ""); showToast("✓ Código copiado"); });
    container.querySelector("#wb-copy-shop")?.addEventListener("click", () => { navigator.clipboard?.writeText(calc.shopping_list || ""); showToast("✓ Lista de compras copiada"); });
    container.querySelector("#wb-import-b64")?.addEventListener("click", () => { wbImportOpen = !wbImportOpen; render(); });
    container.querySelector("#wb-import-cancel")?.addEventListener("click", () => { wbImportOpen = false; render(); });
    container.querySelector("#wb-import-apply")?.addEventListener("click", async () => {
      const code = (container.querySelector("#wb-import-input")?.value || "").trim();
      if (!code) return;
      const r = await window.pywebview.api.import_weapon_build(code);
      if (r?.ok) { wbWeaponId = r.weapon_id; wbSlots = r.slots || {}; wbImportOpen = false; render(); showToast("✓ Build importada"); }
      else showToast(r?.error || "Código inválido");
    });
  }

  render();
};

/* ================= 3. AMMUNITION ================= */
window.TTCViews.renderAmmunitionView = async function (container) {
  const data = await window.pywebview.api.get_ballistics_data();
  let search = "", caliber = "TODOS", sortKey = "penetration_power", limit = 36;

  container.innerHTML = `
    <section class="ti-page-hero">
      <div class="ti-page-hero-left">
        <div class="ti-hero-icon-sq">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
        </div>
        <div style="min-width:0;flex:1">
          <div class="ti-eyebrow">ITEMS &amp; COMBAT / AMMUNITION</div>
          <h1 class="ti-page-title">Ammunition</h1>
          <p class="ti-page-sub">Compará daño, penetración, daño a armadura y velocidad inicial entre ${data.ammunition.length} proyectiles.</p>
        </div>
      </div>
      <div class="ti-page-hero-right">
        <div class="ti-seg-tabs">
          <button class="ti-seg-btn" id="am-go-wpn" type="button">Weapons</button>
          <button class="ti-seg-btn active" type="button">Ammunition</button>
          <button class="ti-seg-btn" id="am-go-duel" type="button">Ammo vs Armour</button>
        </div>
      </div>
    </section>

    <div class="ti-panel" style="margin-bottom:16px">
      <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
        <input class="ti-input" id="am-q" value="" placeholder="Buscar munición (M80A1, BP, M995, SNB, RIP…)" style="flex:1;min-width:220px" />
        <select class="ti-select" id="am-cal">
          <option value="TODOS">Todos los calibres (${data.calibers.length})</option>
          ${data.calibers.map(c => {
            const cid = typeof c === "string" ? c : c.id;
            const clbl = typeof c === "string" ? c : (c.label || c.id);
            return `<option value="${escapeHtml(cid)}">${escapeHtml(clbl)}</option>`;
          }).join("")}
        </select>
        <select class="ti-select" id="am-sort">
          <option value="penetration_power">Ordenar: Penetration</option>
          <option value="damage">Ordenar: Damage</option>
          <option value="armor_damage">Ordenar: Armour damage</option>
          <option value="initial_speed">Ordenar: Initial velocity</option>
        </select>
        <span id="am-count" style="font-size:12px;color:var(--ti-text-dim)">${data.ammunition.length} proyectiles</span>
      </div>
    </div>

    <div class="ti-panel ttc-chart-card">
      <div class="ttc-chart-head">
        <div>
          <div class="ti-eyebrow" style="margin:0;color:var(--ti-gold)">GRÁFICO BALÍSTICO · DAÑO VS PENETRACIÓN</div>
          <div style="font-size:12px;color:var(--ti-text-muted)">Pasá el mouse por un nodo para inspeccionar · clic para simular en Ammo vs Armour</div>
        </div>
        <div class="ttc-chart-legend">
          <span><i class="ttc-legend-dot" style="background:#f87171"></i>Pen 50+ (C6)</span>
          <span><i class="ttc-legend-dot" style="background:#f5b041"></i>40–49 (C5)</span>
          <span><i class="ttc-legend-dot" style="background:#d7b981"></i>30–39 (C4)</span>
          <span><i class="ttc-legend-dot" style="background:#a9c8df"></i>20–29 (C3)</span>
          <span><i class="ttc-legend-dot" style="background:#91ad7b"></i>&lt;20</span>
        </div>
      </div>
      <div id="am-scatter-host"></div>
    </div>

    <div id="am-grid-wrap"></div>
  `;

  function drawCards() {
    const q = search.trim().toLowerCase();
    const rows = data.ammunition.filter(a =>
      (caliber === "TODOS" || a.caliber === caliber)
      && (!q || `${a.name} ${a.caliber} ${a.caliber_label || ""}`.toLowerCase().includes(q))
    ).sort((a, b) => Number(b[sortKey] || 0) - Number(a[sortKey] || 0));

    const scatterHost = container.querySelector("#am-scatter-host");
    if (scatterHost && window.TTCCharts?.renderBallisticsScatter) {
      window.TTCCharts.renderBallisticsScatter(scatterHost, rows, {
        onSelectAmmo: (ammo) => window.switchTab?.("ballistics", { subtab: "duel", ammoName: ammo.name }),
      });
    }

    const cnt = container.querySelector("#am-count");
    if (cnt) cnt.textContent = `${rows.length} proyectiles`;

    const shown = rows.slice(0, limit);
    const wrap = container.querySelector("#am-grid-wrap");
    wrap.innerHTML = `
      <div class="ti-grid-3">
        ${shown.map(a => `
          <div class="ti-subcard" style="padding:16px;gap:12px">
            <div style="display:flex;align-items:center;gap:12px">
              <div class="ti-ammo-thumb">
                <img src="${escapeHtml(a.icon_url || "/cache/ammo/_default_ammo.webp")}" alt="${escapeHtml(a.name)}" loading="lazy" onerror="this.onerror=null;this.src='/cache/ammo/_default_ammo.webp'" />
              </div>
              <div style="flex:1;min-width:0">
                <div style="font-size:12px;color:var(--ti-text-muted)">${escapeHtml(a.caliber_label || a.caliber)}</div>
                <div style="font-size:15px;font-weight:700;color:var(--ti-text);line-height:1.25;margin-top:2px">${escapeHtml(a.name)}</div>
              </div>
              <button class="ti-btn-dark" data-duel-ammo="${escapeHtml(a.name)}" type="button" style="height:28px;padding:0 9px;font-size:11.5px">Simular</button>
            </div>
            ${_ammoStatBarsHtml(a)}
            <div style="display:flex;justify-content:space-between;align-items:center;padding-top:8px;border-top:1px solid var(--ti-divider);font-size:12px">
              <span style="color:var(--ti-text-dim)">Initial velocity</span>
              <span style="font-family:var(--font-mono);font-weight:700;color:var(--ti-text)">${a.initial_speed ? `${Math.round(a.initial_speed)} m/s` : "—"}</span>
            </div>
          </div>
        `).join("")}
      </div>
      ${rows.length > limit ? `<div style="margin-top:16px;text-align:center"><button class="ti-btn-dark" id="am-more" type="button">Mostrar más (${rows.length - limit} restantes)</button></div>` : ""}
    `;

    wrap.querySelectorAll("[data-duel-ammo]").forEach(btn => btn.addEventListener("click", () => {
      window.switchTab?.("ballistics", { subtab: "duel", ammoName: btn.dataset.duelAmmo });
    }));
    wrap.querySelector("#am-more")?.addEventListener("click", () => { limit += 36; drawCards(); });
  }

  container.querySelector("#am-go-wpn")?.addEventListener("click", () => window.switchTab?.("weapons", { subtab: "arsenal" }));
  container.querySelector("#am-go-duel")?.addEventListener("click", () => window.switchTab?.("ballistics", { subtab: "duel" }));
  container.querySelector("#am-q")?.addEventListener("input", (e) => { search = e.target.value; limit = 36; drawCards(); });
  container.querySelector("#am-cal")?.addEventListener("change", (e) => { caliber = e.target.value; limit = 36; drawCards(); });
  container.querySelector("#am-sort")?.addEventListener("change", (e) => { sortKey = e.target.value; drawCards(); });

  drawCards();
};

/* ================= 4. ARMOUR ================= */
window.TTCViews.renderArmourView = async function (container) {
  const armorCache = await window.pywebview.api.get_armor_catalog();
  let aq = "", acat = "Todos", aCls = "Todas", selId = null, limit = 36;

  function renderDetail(cur) {
    container.innerHTML = `
      <div style="margin-bottom:14px">
        <button class="ti-return-btn" id="ar-back" type="button">← Todo el blindaje</button>
      </div>
      <section class="ti-page-hero">
        <div class="ti-page-hero-left" style="align-items:center">
          <div class="ti-thumb-box olive" style="width:90px;height:90px">
            <img src="${escapeHtml(cur.icon_url)}" alt="${escapeHtml(cur.name)}" onerror="this.style.display='none'" />
          </div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">${escapeHtml(cur.category || "Armour")}${cur.material ? ` · ${escapeHtml(cur.material)}` : ""}</div>
            <h1 class="ti-page-title">${escapeHtml(cur.name)}</h1>
            <p class="ti-page-sub">${cur.armor_class ? `Clase Balística ${cur.armor_class}` : `Alcance acústico ${cur.hearing_distance_m || "—"}m`}</p>
          </div>
        </div>
      </section>

      <div class="ti-grid-4" style="margin-bottom:16px">
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Clase / Alcance</div><div class="ti-kpi-num">${cur.armor_class ? `Class ${cur.armor_class}` : `${cur.hearing_distance_m || "—"}m`}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Durability / Ef.</div><div class="ti-kpi-num green">${cur.durability ?? "—"} / ${cur.effective_durability ?? "—"}</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Weight</div><div class="ti-kpi-num blue">${cur.weight_kg ?? "—"} kg</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Ergo penalty</div><div class="ti-kpi-num">${cur.ergo_penalty ?? 0}%</div></div>
      </div>

      <div class="ti-grid-2">
        <div class="ti-panel">
          <div class="ti-eyebrow" style="margin-bottom:0">COBERTURA Y PERFIL</div>
          <div style="font-size:13.5px;color:var(--ti-text-soft);line-height:1.6">${escapeHtml(cur.areas || cur.audio_profile || cur.mount_type || "—")}</div>
        </div>
        <div class="ti-panel">
          <div class="ti-eyebrow" style="color:var(--ti-blue);margin-bottom:0">MOVILIDAD</div>
          <div style="font-size:13.5px;color:var(--ti-text-soft);line-height:1.6">
            ${cur.move_penalty !== undefined ? `Velocidad de movimiento: <strong>${cur.move_penalty}%</strong> · Giro: <strong>${cur.turn_penalty}%</strong>` : "Sin penalizaciones de movilidad."}
          </div>
        </div>
      </div>
    `;
    container.querySelector("#ar-back")?.addEventListener("click", () => { selId = null; renderList(); });
  }

  function renderList() {
    if (selId) {
      const cur = armorCache.find(x => x.id === selId);
      if (cur) { renderDetail(cur); return; }
      selId = null;
    }
    const cats = ["Todos", ...new Set(armorCache.map(x => x.category).filter(Boolean))];
    const catCnt = {};
    for (const x of armorCache) catCnt[x.category] = (catCnt[x.category] || 0) + 1;

    container.innerHTML = `
      <section class="ti-page-hero">
        <div class="ti-page-hero-left">
          <div class="ti-hero-icon-sq">${window.TI.shield}</div>
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow">ITEMS &amp; COMBAT / ARMOUR</div>
            <h1 class="ti-page-title">Armour</h1>
            <p class="ti-page-sub">${armorCache.length} chalecos, placas balísticas Clases 1–6, cascos, visores y auriculares.</p>
          </div>
        </div>
        <div class="ti-page-hero-right">
          <button class="ti-btn-dark" id="ar-go-duel" type="button">Ammo vs Armour →</button>
        </div>
      </section>

      <div class="ti-grid-3" style="margin-bottom:14px">
        ${cats.slice(0, 6).map(c => {
          const cnt = c === "Todos" ? armorCache.length : (catCnt[c] || 0);
          return `
            <button class="ti-subcard clickable ${acat === c ? "is-done" : ""}" data-ar-cat="${escapeHtml(c)}" type="button" style="flex-direction:row;align-items:center;justify-content:space-between;padding:12px 14px;${acat === c ? "border-color:var(--ti-gold);background:var(--ti-hover)" : ""}">
              <span style="font-weight:700;font-size:13.5px;color:var(--ti-text)">${escapeHtml(c)}</span>
              <span class="ti-badge gold">${cnt}</span>
            </button>
          `;
        }).join("")}
      </div>

      <div class="ti-panel" style="margin-bottom:16px">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <input class="ti-input" id="ar-q" value="${escapeHtml(aq)}" placeholder="Buscar placa, chaleco, casco o auricular…" style="flex:1;min-width:220px" />
          <div class="ti-pill-row">
            ${["Todas", "6", "5", "4", "3", "2", "1"].map(cl => `<button class="ti-pill ${aCls === cl ? "active" : ""}" data-ar-cls="${cl}" type="button">${cl === "Todas" ? "All classes" : `Class ${cl}`}</button>`).join("")}
          </div>
          <span id="ar-count" style="font-size:12px;color:var(--ti-text-dim)">${armorCache.length} ítems</span>
        </div>
      </div>

      <div id="ar-grid-wrap"></div>
    `;

    function drawArmor() {
      const q = aq.trim().toLowerCase();
      const list = armorCache.filter(x =>
        (acat === "Todos" || x.category === acat)
        && (aCls === "Todas" || String(x.armor_class || "") === aCls)
        && (!q || `${x.name} ${x.material || ""} ${x.areas || ""} ${x.category || ""}`.toLowerCase().includes(q))
      );
      const cnt = container.querySelector("#ar-count");
      if (cnt) cnt.textContent = `${list.length} ítems`;

      const shown = list.slice(0, limit);
      const wrap = container.querySelector("#ar-grid-wrap");
      wrap.innerHTML = `
        <div class="ti-grid-3">
          ${shown.map(x => {
            const ac = Number(x.armor_class || 0);
            const segs = ac > 0 ? `<div class="ti-class-segs">${[1, 2, 3, 4, 5, 6].map(n => `<span class="ti-class-seg ${n <= ac ? "on" : ""}"></span>`).join("")}</div>` : "";
            return `
              <button class="ti-card-surface clickable" data-open-ar="${escapeHtml(x.id)}" type="button" style="padding:18px;gap:12px">
                <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px">
                  <div class="ti-thumb-box" style="width:80px;height:80px">
                    <img src="${escapeHtml(x.icon_url)}" alt="${escapeHtml(x.name)}" loading="lazy" onerror="this.style.visibility='hidden'" />
                  </div>
                  <div style="text-align:right">
                    <span class="ti-badge gold">${ac ? `Class ${ac}` : `${x.hearing_distance_m || "—"}m`}</span>
                    ${segs}
                  </div>
                </div>
                <div>
                  <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(x.category || "")}${x.material ? ` · ${escapeHtml(x.material)}` : ""}</div>
                  <h3 style="font-size:15.5px;font-weight:700;color:var(--ti-text);margin-top:2px;line-height:1.25">${escapeHtml(x.name)}</h3>
                </div>
                <div style="margin-top:auto;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;padding-top:10px;border-top:1px solid var(--ti-divider)">
                  <div><div style="font-size:11px;color:var(--ti-text-dim)">Durability</div><div style="font-size:13.5px;font-weight:700;font-family:var(--font-mono);color:var(--ti-green-bright)">${x.durability ?? "—"}</div></div>
                  <div><div style="font-size:11px;color:var(--ti-text-dim)">Weight</div><div style="font-size:13.5px;font-weight:700;font-family:var(--font-mono);color:var(--ti-blue)">${x.weight_kg ?? "—"} kg</div></div>
                </div>
              </button>
            `;
          }).join("")}
        </div>
        ${list.length > limit ? `<div style="margin-top:16px;text-align:center"><button class="ti-btn-dark" id="ar-more" type="button">Mostrar más (${list.length - limit} restantes)</button></div>` : ""}
      `;

      wrap.querySelectorAll("[data-open-ar]").forEach(b => b.addEventListener("click", () => { selId = b.dataset.openAr; renderDetail(armorCache.find(x => x.id === selId)); }));
      wrap.querySelector("#ar-more")?.addEventListener("click", () => { limit += 36; drawArmor(); });
    }

    container.querySelector("#ar-go-duel")?.addEventListener("click", () => window.switchTab?.("ballistics", { subtab: "duel" }));
    container.querySelector("#ar-q")?.addEventListener("input", (e) => { aq = e.target.value; limit = 36; drawArmor(); });
    container.querySelectorAll("[data-ar-cat]").forEach(btn => btn.addEventListener("click", () => { acat = btn.dataset.arCat; limit = 36; renderList(); }));
    container.querySelectorAll("[data-ar-cls]").forEach(btn => btn.addEventListener("click", () => {
      aCls = btn.dataset.arCls; limit = 36;
      container.querySelectorAll("[data-ar-cls]").forEach(b => b.classList.toggle("active", b.dataset.arCls === aCls));
      drawArmor();
    }));

    drawArmor();
  }

  renderList();
};

/* ================= 5. AMMO VS ARMOUR (SIMULADOR + MATRIZ C1-C6) ================= */
window.TTCViews.renderAmmoVsArmourView = async function (container, initialAmmoName = "") {
  const data = await window.pywebview.api.get_ballistics_data();
  let selectedAmmo = (initialAmmoName && data.ammunition.find(a => a.name === initialAmmoName)) || data.ammunition[0];
  let armorClass = 4;
  let rpm = 700;
  let ammoFilter = "";
  let sortKey = "penetration_power", sortDesc = true;
  let tableCaliber = "TODOS";

  container.innerHTML = `
    <section class="ti-page-hero">
      <div class="ti-page-hero-left">
        <div class="ti-hero-icon-sq">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M14.5 17.5L3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/></svg>
        </div>
        <div style="min-width:0;flex:1">
          <div class="ti-eyebrow">ITEMS &amp; COMBAT / AMMO VS ARMOUR</div>
          <h1 class="ti-page-title">Ammo vs Armour</h1>
          <p class="ti-page-sub">Simulador de disparos para matar (STK), TTK, comparación contra Bosses y matriz completa Clases 1–6.</p>
        </div>
      </div>
      <div class="ti-page-hero-right">
        <div class="ti-seg-tabs">
          <button class="ti-seg-btn" id="av-go-ammo" type="button">Ammunition</button>
          <button class="ti-seg-btn" id="av-go-armour" type="button">Armour</button>
          <button class="ti-seg-btn active" type="button">Ammo vs Armour</button>
        </div>
      </div>
    </section>

    <div class="ti-grid-2" style="margin-bottom:16px">
      <div class="ti-panel">
        <div class="ti-eyebrow" style="margin-bottom:0">PROYECTIL</div>
        <input class="ti-input" id="d-ammo-q" value="" placeholder="Filtrar bala en el selector…" />
        <select class="ti-select" id="d-ammo" style="width:100%;min-width:0"></select>
        <div id="d-ammo-bars"></div>
      </div>

      <div class="ti-panel">
        <div class="ti-eyebrow" style="color:var(--ti-blue);margin-bottom:0">BLINDAJE OBJETIVO Y RPM</div>
        <div class="ti-pill-row" id="d-cls-pills">
          ${[1, 2, 3, 4, 5, 6].map(c => `<button class="ti-pill ${c === armorClass ? "active" : ""}" data-cls="${c}" type="button">Class ${c}</button>`).join("")}
        </div>
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
          <label for="d-rpm" style="font-size:12.5px;color:var(--ti-text-muted)">RPM:</label>
          <input class="ti-input" id="d-rpm" type="number" min="100" max="1500" value="${rpm}" style="width:90px;height:34px" />
          ${[600, 700, 850, 1000].map(v => `<button class="ti-pill ${rpm === v ? "active" : ""}" data-rpm="${v}" type="button">${v}</button>`).join("")}
        </div>
      </div>
    </div>

    <div id="d-sim-out" style="margin-bottom:22px"></div>

    <div class="ti-panel" style="margin-bottom:12px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <div class="ti-eyebrow" style="margin:0">MATRIZ COMPLETA POR CLASE (C1–C6)</div>
        <select class="ti-select" id="av-tcal" style="max-width:100%;min-width:0;height:34px">
          <option value="TODOS">Todos los calibres</option>
          ${data.calibers.map(c => {
            const cid = typeof c === "string" ? c : c.id;
            const clbl = typeof c === "string" ? c : (c.label || c.id);
            return `<option value="${escapeHtml(cid)}">${escapeHtml(clbl)}</option>`;
          }).join("")}
        </select>
      </div>
      <div id="av-table-wrap"></div>
    </div>
  `;

  function populateAmmoSelect() {
    const q = ammoFilter.trim().toLowerCase();
    const list = data.ammunition.filter(a => !q || `${a.name} ${a.caliber} ${a.caliber_label || ""}`.toLowerCase().includes(q));
    const usable = list.length ? list : data.ammunition;
    if (!usable.includes(selectedAmmo)) selectedAmmo = usable[0];
    const sel = container.querySelector("#d-ammo");
    sel.innerHTML = usable.map(a => {
      const idx = data.ammunition.indexOf(a);
      return `<option value="${idx}" ${a === selectedAmmo ? "selected" : ""}>${escapeHtml(a.name)} (${escapeHtml(a.caliber_label || a.caliber)} · Dmg ${a.damage} / Pen ${a.penetration_power})</option>`;
    }).join("");
    container.querySelector("#d-ammo-bars").innerHTML = `
      <div style="display:flex;align-items:center;gap:12px;margin:8px 0">
        <div class="ti-ammo-thumb" style="width:52px;height:52px">
          <img src="${escapeHtml(selectedAmmo?.icon_url || "/cache/ammo/_default_ammo.webp")}" alt="${escapeHtml(selectedAmmo?.name || "")}" onerror="this.onerror=null;this.src='/cache/ammo/_default_ammo.webp'" />
        </div>
        <div style="flex:1;min-width:0">
          <strong style="font-size:13.5px;color:var(--ti-text)">${escapeHtml(selectedAmmo?.name || "")}</strong>
          <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(selectedAmmo?.caliber_label || selectedAmmo?.caliber || "")}</div>
        </div>
      </div>
      ${_ammoStatBarsHtml(selectedAmmo)}
    `;
  }

  async function runSim() {
    if (!selectedAmmo) return;
    const sim = await window.pywebview.api.simulate_ballistics_duel(
      selectedAmmo.damage, selectedAmmo.penetration_power, selectedAmmo.armor_damage, armorClass, 50, rpm
    );
    const stk = sim.stk || {};
    container.querySelector("#d-sim-out").innerHTML = `
      <div class="ti-grid-4" style="margin-bottom:14px">
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Thorax STK</div><div class="ti-kpi-num">${stk.stk ?? "—"} tiros</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Time to Kill</div><div class="ti-kpi-num green">${stk.ttk_ms ?? 0} ms</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">1st Shot Pen</div><div class="ti-kpi-num blue">${stk.first_shot_pen_pct ?? 0}%</div></div>
        <div class="ti-kpi-box"><div class="ti-kpi-lbl">Leg Meta</div><div class="ti-kpi-num">${sim.leg_meta ?? "—"} tiros</div></div>
      </div>
      <div class="ti-panel" style="margin-bottom:14px">${_ammoTierStripHtml(selectedAmmo)}</div>
      <div class="ti-panel">
        <div class="ti-eyebrow" style="margin-bottom:0">VS BOSSES DE TARKOV</div>
        <div class="ti-grid-3">
          ${(sim.bosses || []).map(b => `
            <div class="ti-subcard">
              <strong style="color:var(--ti-gold)">${escapeHtml(b.target)}</strong>
              <div style="font-size:12.5px;color:var(--ti-green);font-weight:700">${escapeHtml(b.verdict)} (${b.pen_pct}%)</div>
            </div>
          `).join("")}
        </div>
      </div>
    `;
  }

  function drawTable() {
    const rows = data.ammunition
      .filter(a => tableCaliber === "TODOS" || a.caliber === tableCaliber)
      .slice()
      .sort((a, b) => sortDesc ? Number(b[sortKey] || 0) - Number(a[sortKey] || 0) : Number(a[sortKey] || 0) - Number(b[sortKey] || 0));

    const wrap = container.querySelector("#av-table-wrap");
    wrap.innerHTML = `
      <div class="ti-table-wrap">
        <table class="ti-table">
          <thead>
            <tr>
              <th>Ammo</th>
              <th>Calibre</th>
              <th data-tsort="damage">Dmg</th>
              <th data-tsort="penetration_power">Pen</th>
              <th data-tsort="armor_damage">Arm%</th>
              <th>C1</th><th>C2</th><th>C3</th><th>C4</th><th>C5</th><th>C6</th>
            </tr>
          </thead>
          <tbody>
            ${rows.map(a => `
              <tr>
                <td><strong>${escapeHtml(a.name)}</strong></td>
                <td style="color:var(--ti-text-muted)">${escapeHtml(a.caliber_label || a.caliber)}</td>
                <td style="font-family:var(--font-mono);font-weight:700">${a.damage}</td>
                <td style="font-family:var(--font-mono);font-weight:800;color:var(--ti-green)">${a.penetration_power}</td>
                <td style="font-family:var(--font-mono);color:var(--ti-blue)">${a.armor_damage}%</td>
                ${[1, 2, 3, 4, 5, 6].map(c => {
                  const v = a.tiers?.[String(c)] ?? 0;
                  return `<td><span class="ti-tier-cell t${v}">${v}</span></td>`;
                }).join("")}
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    `;
    wrap.querySelectorAll("[data-tsort]").forEach(th => th.addEventListener("click", () => {
      if (sortKey === th.dataset.tsort) sortDesc = !sortDesc;
      else { sortKey = th.dataset.tsort; sortDesc = true; }
      drawTable();
    }));
  }

  container.querySelector("#av-go-ammo")?.addEventListener("click", () => window.switchTab?.("ballistics", { subtab: "matrix" }));
  container.querySelector("#av-go-armour")?.addEventListener("click", () => window.switchTab?.("ballistics", { subtab: "armor" }));
  container.querySelector("#d-ammo-q")?.addEventListener("input", (e) => { ammoFilter = e.target.value; populateAmmoSelect(); runSim(); });
  container.querySelector("#d-ammo")?.addEventListener("change", (e) => {
    selectedAmmo = data.ammunition[Number(e.target.value)] || data.ammunition[0];
    container.querySelector("#d-ammo-bars").innerHTML = `
      <div style="display:flex;align-items:center;gap:12px;margin:8px 0">
        <div class="ti-ammo-thumb" style="width:52px;height:52px">
          <img src="${escapeHtml(selectedAmmo?.icon_url || "/cache/ammo/_default_ammo.webp")}" alt="${escapeHtml(selectedAmmo?.name || "")}" onerror="this.onerror=null;this.src='/cache/ammo/_default_ammo.webp'" />
        </div>
        <div style="flex:1;min-width:0">
          <strong style="font-size:13.5px;color:var(--ti-text)">${escapeHtml(selectedAmmo?.name || "")}</strong>
          <div style="font-size:11.5px;color:var(--ti-text-muted)">${escapeHtml(selectedAmmo?.caliber_label || selectedAmmo?.caliber || "")}</div>
        </div>
      </div>
      ${_ammoStatBarsHtml(selectedAmmo)}
    `;
    runSim();
  });
  container.querySelectorAll("[data-cls]").forEach(btn => btn.addEventListener("click", () => {
    armorClass = Number(btn.dataset.cls);
    container.querySelectorAll("[data-cls]").forEach(b => b.classList.toggle("active", Number(b.dataset.cls) === armorClass));
    runSim();
  }));
  container.querySelector("#d-rpm")?.addEventListener("change", (e) => {
    rpm = Math.max(100, Number(e.target.value) || 700); e.target.value = rpm;
    container.querySelectorAll("[data-rpm]").forEach(b => b.classList.toggle("active", Number(b.dataset.rpm) === rpm));
    runSim();
  });
  container.querySelectorAll("[data-rpm]").forEach(btn => btn.addEventListener("click", () => {
    rpm = Number(btn.dataset.rpm);
    const inp = container.querySelector("#d-rpm"); if (inp) inp.value = rpm;
    container.querySelectorAll("[data-rpm]").forEach(b => b.classList.toggle("active", Number(b.dataset.rpm) === rpm));
    runSim();
  }));
  container.querySelector("#av-tcal")?.addEventListener("change", (e) => { tableCaliber = e.target.value; drawTable(); });

  populateAmmoSelect();
  await runSim();
  drawTable();
};
