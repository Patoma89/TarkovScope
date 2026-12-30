/* =====================================================================
   TTC — Tactical Tarkov Companion (Controlador Offline Completo)
   ===================================================================== */

window.TTC_LANG = "es";
window.TTC_GAME_MODE = "pvp";
window.TTCViews = window.TTCViews || {};

window.TI = {
  chevron: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>`,
  mapPin: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>`,
  check: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><polyline points="20 6 9 17 4 12"/></svg>`,
  clock: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>`,
  users: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/></svg>`,
  shield: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
  ammoBoxSvg: `<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#c2b28b" stroke-width="1.4"><rect x="6" y="10" width="4" height="10" rx="1"/><path d="M8 4l2 6H6l2-6z"/><rect x="14" y="10" width="4" height="10" rx="1"/><path d="M16 4l2 6h-4l2-6z"/></svg>`,
  hideoutIcons: {
    default: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M3 20h18"/><path d="M5 20V8l7-4 7 4v12"/><path d="M9 20v-6h6v6"/></svg>`,
  },
  achBadgeHtml(a) {
    if (a?.icon_url) {
      return `<img class="ti-ach-img" src="${escapeHtml(a.icon_url)}" alt="${escapeHtml(a.name)}" loading="lazy" onerror="this.onerror=null;this.src='/cache/achievements/_default_common.png'" />`;
    }
    return `<img class="ti-ach-img" src="/cache/achievements/_default_common.png" alt="${escapeHtml(a?.name || "")}" loading="lazy" />`;
  },
};

const LEGACY_SKIN_MAP = {
  terragroup_clean: "tarkov_index_light",
  tarkov_classic: "tarkov_index_dark",
  tactical_slate: "tarkov_index_dark",
  modern_obsidian: "tarkov_index_dark",
};

const SKINS_PALETTE = {
  tarkov_index_dark:  { mode: "dark",  icon: "🌙", name: "TTC Dark",      gold: "#d7b981", bright: "#e8cf9d", hover: "#242c21", bg: "#101210", shell: "#161916", card: "#191e19", inset: "#121612", border: "#252d25", borderStrong: "#394237", text: "#f2f4f0", soft: "#d6dbd3", muted: "#a6aea3", green: "#91ad7b", blue: "#a9c8df", red: "#d96b6b" },
  tarkov_index_light: { mode: "light", icon: "☀️", name: "TTC Light",     gold: "#8c6d2c", bright: "#75581d", hover: "#e4eadf", bg: "#f3f5f1", shell: "#eaede7", card: "#ffffff", inset: "#f7f8f5", border: "#d8ddd3", borderStrong: "#c3cbbd", text: "#171a16", soft: "#2c312b", muted: "#586056", green: "#3f6f36", blue: "#2f658c", red: "#b83d3d" },
  labs_nvg:           { mode: "dark",  icon: "🧪", name: "Labs NVG",      gold: "#4ade80", bright: "#86efac", hover: "#162430", bg: "#070b0e", shell: "#090f14", card: "#0e171f", inset: "#05090c", border: "#152432", borderStrong: "#243c52", text: "#f0fdf4", soft: "#d1f7e3", muted: "#b8d8e8", green: "#22c55e", blue: "#38bdf8", red: "#fb7185" },
  kord_breach:        { mode: "dark",  icon: "🔥", name: "Kord Breach",   gold: "#e68c3a", bright: "#f2b65a", hover: "#2e261f", bg: "#121110", shell: "#191614", card: "#1f1b18", inset: "#161412", border: "#2c2621", borderStrong: "#43382f", text: "#f5f1eb", soft: "#dfd7cc", muted: "#b5aa9c", green: "#6cb378", blue: "#7fa8c4", red: "#df5a4f" },
  untar_peacekeeper:  { mode: "dark",  icon: "🛡️", name: "UNTAR Control", gold: "#4da6e8", bright: "#74bef5", hover: "#1e324b", bg: "#0b121b", shell: "#101a28", card: "#142132", inset: "#0e1622", border: "#1f3047", borderStrong: "#2f4a6d", text: "#eff6fc", soft: "#d0e2f2", muted: "#97b4cf", green: "#57c496", blue: "#8ed0ff", red: "#e86b6b" },
  halloween_cultist:  { mode: "dark",  icon: "🎃", name: "Halloween",     gold: "#ff8a2b", bright: "#ffaa61", hover: "#231933", bg: "#0b0710", shell: "#100b17", card: "#171122", inset: "#09060e", border: "#241b35", borderStrong: "#372a4d", text: "#fff7ed", soft: "#fde7d4", muted: "#d8c3b8", green: "#22c55e", blue: "#a78bfa", red: "#f43f5e" },
};

const I18N_UI = {
  es: {
    brand_sub: "TACTICAL TARKOV COMPANION",
    nav_kb: "INICIO",
    tab_cc: "Overview",
    nav_prog: "PROGRESIÓN",
    tab_quests: "Quests",
    tab_quests_hub: "Quests & Traders",
    tab_expeditions_hub: "Historia & Expediciones",
    tab_seasons_hub: "Seasons & Battle Pass",
    tab_pmc_hub: "PMC",
    tab_ballistics_hub: "Balística",
    tab_economy_hub: "Ítems & Refugio",
    tab_raid_planner: "Quest Planner",
    tab_kord_breach: "Kord Breach (Docs)",
    tab_s2_untar: "Season 2: UNTAR",
    tab_eotl: "End of the Line",
    tab_lightkeeper: "Lightkeeper",
    tab_icebreaker: "Icebreaker",
    tab_terminal: "Terminal",
    tab_story: "Main Story",
    tab_kappa: "Road to Kappa",
    tab_skills: "Skills & Mastery",
    tab_ach: "Achievements",
    nav_items_combat: "ÍTEMS Y COMBATE",
    tab_items: "Items",
    tab_containers: "Secure Containers",
    tab_weapons: "Weapons",
    tab_builder: "Weapon Builder",
    tab_ammo: "Ammunition",
    tab_armour: "Armour",
    tab_duel: "Ammo vs Armour",
    nav_raid: "UBICACIONES Y ENCUENTROS",
    tab_maps: "Maps",
    tab_bosses: "Bosses & Enemies",
    nav_eco: "ECONOMÍA Y HIDEOUT",
    tab_traders: "Traders",
    tab_hideout: "Hideout",
    tab_crafting: "Crafting",
    nav_info: "INFORMACIÓN DEL JUEGO",
    tab_patch_notes: "Patch Notes",
    tab_patch_sub: "Historial TTC y novedades",
    footer_status: "Offline en cada PC",
    footer_sub: "Sin cuentas ni registro · SQLite local",
    hud_search_short: "Buscar",
    hud_search: "Buscar quests, ítems, skills, mapas...",
    btn_update: "Actualizar",
    mode_select_title: "SELECT GAME MODE",
    mode_select_sub: "Cambiá entre perfiles de progresión independientes.",
    mode_pvp_sub: "PvP Permanente",
    mode_pve_sub: "PvE Permanente",
    ref_library: "BASE DE DATOS TÁCTICA OFFLINE",
    cc_hero_html: `TACTICAL TARKOV<br><span>COMPANION.</span>`,
    cc_hero_sub: "Quests con pines exactos en mapa, Quest Planner, Season 2 UNTAR Control (1.4.0.0), End of the Line, Lightkeeper, Skills 0–51, armas, munición y refugio en tu PC.",
    btn_plan_raid: "Abrir Quest Planner →",
    btn_open_kord: "Abrir Season 2: UNTAR →",
    btn_explore_db: "Explorar la base de datos ↓",
    browse_db: "Explorar la base de datos",
    browse_db_sub: "Todo lo que necesitás, organizado en un solo lugar.",
    profile_modal_title: "Perfil PMC y Configuración",
    hud_pmc_lvl: "Nivel PMC (1–79)",
    profile_lang_lbl: "Idioma de interfaz",
    profile_skin_lbl: "Tema / Skin",
    profile_ontop_lbl: "Ventana siempre encima (Ctrl+Alt+T)",
    btn_sync_cache: "Sincronizar Caché Local",
    btn_export_json: "Exportar Respaldo JSON",
    btn_socials: "Redes de Patoma89",
    pn_modal_title: "Notas de Versión — TTC",
    pn_modal_sub: "Historial de actualizaciones de Tactical Tarkov Companion",
    upd_modal_title: "Actualizador GitHub — TTC",
    card_quests_t: "Quests",
    card_quests_d: "486 misiones (incl. End of the Line y Season 2) con pines en mapa y guías de los 11 traders.",
    card_planner_t: "Quest Planner",
    card_planner_d: "Secuencia óptima de raids según tus metas y ruta mínima desde el spawn.",
    card_s2_t: "Season 2: UNTAR",
    card_s2_d: "Modificadores globales UNTAR Control (1.4.0.0), GPS Navigator y Battle Pass.",
    card_kord_t: "Kord Breach (Docs)",
    card_kord_d: "Mapa interactivo de documentos Season 1 (kordmap.wiki) y guía offline.",
    card_eotl_t: "End of the Line",
    card_eotl_d: "Búnker bajo Peak Likhapallo (1.4.0.0), cadena The Guiding Hand y boss Povodyr.",
    card_lk_t: "Lightkeeper",
    card_lk_d: "Guía completa de acceso a la isla (To the Light 01–09), DSP y recompensas.",
    card_icebreaker_t: "Icebreaker",
    card_icebreaker_d: "Expedición al rompehielos Boreas, tarifas, escalado Solo/Duo/Trio y tarjetas.",
    card_terminal_t: "Terminal",
    card_terminal_d: "Incursión final en el puerto Terminal, 4 finales, Black Division y RUAF.",
    card_story_t: "Main Story",
    card_story_d: "Los 10 capítulos de la campaña principal, investigaciones, finales y galerías.",
    card_kappa_t: "Road to Kappa",
    card_kappa_d: "Misiones obligatorias de Collector y los 49 ítems Found in Raid del alijo Kappa.",
    card_skills_t: "Skills & Mastery",
    card_skills_d: "Simulador interactivo 0–51, efectos por nivel, Perks Élite y Prestige 1–6.",
    card_ach_t: "Achievements",
    card_ach_d: "Requisitos, rareza, emblemas oficiales y seguimiento de los 235 logros.",
    card_items_t: "Items",
    card_items_d: "Ítems FiR, Collector Kappa, Llaves, Medicina y Trueques con miniaturas reales.",
    card_cont_t: "Secure Containers",
    card_cont_d: "Contenedores seguros, rigs, mochilas y comparativa SICC vs Docs.",
    card_weapons_t: "Weapons",
    card_weapons_d: "Las 121 armas con calibre, cadencia RPM, ergonomía y builds meta (incl. 1.4.0).",
    card_builder_t: "Weapon Builder",
    card_builder_d: "Workbench interactivo de accesorios por ranura con stats y miniaturas reales.",
    card_ammo_t: "Ammunition",
    card_ammo_d: "Compará daño, penetración, daño de armadura y velocidad de 204 proyectiles.",
    card_armour_t: "Armour",
    card_armour_d: "261 chalecos, placas balísticas Clases 1–6, cascos, visores y auriculares.",
    card_duel_t: "Ammo vs Armour",
    card_duel_d: "Simulador de penetración por clase, STK, TTK y enfrentamiento contra Bosses.",
    card_maps_t: "Maps",
    card_maps_d: "Ubicaciones, extracciones PMC/Scav, zonas de bosses y marcadores propios.",
    card_bosses_t: "Bosses & Enemies",
    card_bosses_d: "14 bosses con tasas PvP/PvE, escoltas, Povodyr y las 7 facciones enemigas.",
    card_traders_t: "Traders",
    card_traders_d: "Comerciantes, inventario por nivel LL1–LL4, requisitos y desbloqueos.",
    card_hideout_t: "Hideout",
    card_hideout_d: "26 estaciones del Refugio, niveles, requisitos y seguimiento visual.",
    card_crafting_t: "Crafting",
    card_crafting_d: "Recetas, materiales y estaciones de crafteo para ítems FiR y equipo.",
    card_notes_t: "Patch Notes",
    card_notes_d: "Historial de versiones y novedades de TTC — Tactical Tarkov Companion.",
  },
  en: {
    brand_sub: "TACTICAL TARKOV COMPANION",
    nav_kb: "HOME",
    tab_cc: "Overview",
    nav_prog: "PROGRESSION",
    tab_quests: "Quests",
    tab_quests_hub: "Quests & Traders",
    tab_expeditions_hub: "Story & Expeditions",
    tab_seasons_hub: "Seasons & Battle Pass",
    tab_pmc_hub: "PMC",
    tab_ballistics_hub: "Ballistics",
    tab_economy_hub: "Items & Hideout",
    tab_raid_planner: "Quest Planner",
    tab_kord_breach: "Kord Breach (Docs)",
    tab_s2_untar: "Season 2: UNTAR",
    tab_eotl: "End of the Line",
    tab_lightkeeper: "Lightkeeper",
    tab_icebreaker: "Icebreaker",
    tab_terminal: "Terminal",
    tab_story: "Main Story",
    tab_kappa: "Road to Kappa",
    tab_skills: "Skills & Mastery",
    tab_ach: "Achievements",
    nav_items_combat: "ITEMS & COMBAT",
    tab_items: "Items",
    tab_containers: "Secure Containers",
    tab_weapons: "Weapons",
    tab_builder: "Weapon Builder",
    tab_ammo: "Ammunition",
    tab_armour: "Armour",
    tab_duel: "Ammo vs Armour",
    nav_raid: "LOCATIONS & ENCOUNTERS",
    tab_maps: "Maps",
    tab_bosses: "Bosses & Enemies",
    nav_eco: "ECONOMY & HIDEOUT",
    tab_traders: "Traders",
    tab_hideout: "Hideout",
    tab_crafting: "Crafting",
    nav_info: "GAME INFORMATION",
    tab_patch_notes: "Patch Notes",
    tab_patch_sub: "TTC changelog & releases",
    footer_status: "Offline on your PC",
    footer_sub: "Offline account-free · Local SQLite",
    hud_search_short: "Search",
    hud_search: "Search quests, items, skills, maps...",
    btn_update: "Update",
    mode_select_title: "SELECT GAME MODE",
    mode_select_sub: "Switch between independent progression profiles.",
    mode_pvp_sub: "Permanent PvP",
    mode_pve_sub: "Permanent PvE",
    ref_library: "OFFLINE TACTICAL DATABASE",
    cc_hero_html: `TACTICAL TARKOV<br><span>COMPANION.</span>`,
    cc_hero_sub: "Pinned quest objectives on tactical maps, Quest Planner, Season 2 UNTAR Control (1.4.0.0), End of the Line, Lightkeeper, Skills 0–51, weapons, ammo and hideout.",
    btn_plan_raid: "Open Quest Planner →",
    btn_open_kord: "Open Season 2: UNTAR →",
    btn_explore_db: "Browse the database ↓",
    browse_db: "Browse the database",
    browse_db_sub: "Everything you need, organised in one place.",
    profile_modal_title: "PMC Profile & Settings",
    hud_pmc_lvl: "PMC Level (1–79)",
    profile_lang_lbl: "Interface language",
    profile_skin_lbl: "Theme / Skin",
    profile_ontop_lbl: "Always on top (Ctrl+Alt+T)",
    btn_sync_cache: "Sync Local Cache",
    btn_export_json: "Export JSON Backup",
    btn_socials: "Patoma89 Socials",
    pn_modal_title: "Patch Notes — TTC",
    pn_modal_sub: "Release changelog for Tactical Tarkov Companion",
    upd_modal_title: "GitHub Updater — TTC",
    card_quests_t: "Quests",
    card_quests_d: "486 quests (incl. End of the Line & Season 2) with map pins and guides across 11 traders.",
    card_planner_t: "Quest Planner",
    card_planner_d: "Optimal raid sequence from your Trader or Kappa goals and shortest spawn route.",
    card_s2_t: "Season 2: UNTAR",
    card_s2_d: "UNTAR Control global modifiers (1.4.0.0), GPS Navigator and Battle Pass.",
    card_kord_t: "Kord Breach (Docs)",
    card_kord_d: "Season 1 interactive documents map (kordmap.wiki) and offline guide.",
    card_eotl_t: "End of the Line",
    card_eotl_d: "Underground bunker beneath Peak Likhapallo (1.4.0.0), The Guiding Hand & Povodyr boss.",
    card_lk_t: "Lightkeeper",
    card_lk_d: "Full island unlock guide (To the Light 01–09), DSP transmitter and rewards.",
    card_icebreaker_t: "Icebreaker",
    card_icebreaker_d: "Icebreaker Boreas expedition, fare items, Solo/Duo/Trio scaling and keycards.",
    card_terminal_t: "Terminal",
    card_terminal_d: "Final port Terminal raid, all 4 endings, Black Division and RUAF.",
    card_story_t: "Main Story",
    card_story_d: "All 10 main campaign chapters, investigations, endings and galleries.",
    card_kappa_t: "Road to Kappa",
    card_kappa_d: "Collector required quests and all 49 Found in Raid items.",
    card_skills_t: "Skills & Mastery",
    card_skills_d: "Interactive 0–51 skill simulator, level bonuses, Elite perks and Prestige 1–6.",
    card_ach_t: "Achievements",
    card_ach_d: "Requirements, rarity badges and tracking across 235 achievements.",
    card_items_t: "Items",
    card_items_d: "FiR items, Collector Kappa, Keys, Medical and Barters with real thumbnails.",
    card_cont_t: "Secure Containers",
    card_cont_d: "Secure containers, rigs, backpacks and SICC vs Docs comparison.",
    card_weapons_t: "Weapons",
    card_weapons_d: "All 121 weapons with fire rate, ergonomics and meta builds (incl. 1.4.0).",
    card_builder_t: "Weapon Builder",
    card_builder_d: "Interactive attachment workbench with live stats and real thumbnails.",
    card_ammo_t: "Ammunition",
    card_ammo_d: "Compare damage, penetration, armour damage and velocity across 204 rounds.",
    card_armour_t: "Armour",
    card_armour_d: "261 armour vests, ballistic plates Class 1–6, helmets and headsets.",
    card_duel_t: "Ammo vs Armour",
    card_duel_d: "Class penetration ratings, STK/TTK simulator and boss comparisons.",
    card_maps_t: "Maps",
    card_maps_d: "Locations, PMC/Scav extracts, boss zones and interactive custom pins.",
    card_bosses_t: "Bosses & Enemies",
    card_bosses_d: "Bosses with live PvP/PvE spawn rates, guards and 7 enemy factions.",
    card_traders_t: "Traders",
    card_traders_d: "Traders, LL1–LL4 stock assortments, loyalty requirements and unlocks.",
    card_hideout_t: "Hideout",
    card_hideout_d: "26 Hideout stations, construction requirements and visual tracking.",
    card_crafting_t: "Crafting",
    card_crafting_d: "Recipes, materials and station requirements for crafting.",
    card_notes_t: "Patch Notes",
    card_notes_d: "TTC — Tactical Tarkov Companion changelog and version archive.",
  },
};

const state = {
  bootstrap: null,
  cc: null,
  activeTab: "command_center",
  activeSubtab: "",
  gameMode: "pvp",
  skinId: "tarkov_index_dark",
  pmcLevel: 1,
  alwaysOnTop: false,
  frameless: false,
  maximized: false,
  sidebarCollapsed: false,
  navHistory: [],
  searchDebounce: null,
};
window.TTCState = state;

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}
window.escapeHtml = escapeHtml;

function showToast(msg, type = "info") {
  if (window.TTCKit?.showToast) {
    window.TTCKit.showToast(msg, type);
    return;
  }
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove("show"), 2600);
}
window.showToast = showToast;

function applySkin(skinId) {
  const mapped = LEGACY_SKIN_MAP[skinId] || skinId;
  const clean = SKINS_PALETTE[mapped] ? mapped : "tarkov_index_dark";
  state.skinId = clean;
  const raw = state.bootstrap?.skins?.[clean] || {};
  const fb = SKINS_PALETTE[clean];
  const isLight = fb.mode === "light";
  const root = document.documentElement;
  root.setAttribute("data-skin", clean);
  root.setAttribute("data-theme-mode", isLight ? "light" : "dark");
  const setVar = (k, v) => { if (v) root.style.setProperty(k, v); };
  setVar("--ti-bg", raw.bg_dark || fb.bg);
  setVar("--ti-shell", raw.bg_deep || fb.shell);
  setVar("--ti-card", raw.bg_card || fb.card);
  setVar("--ti-inset", raw.bg_inset || fb.inset);
  setVar("--ti-hover", raw.bg_card_hover || fb.hover);
  setVar("--ti-border", raw.slate_800 || raw.border || fb.border);
  setVar("--ti-border-strong", raw.slate_700 || raw.border_alt || fb.borderStrong);
  setVar("--ti-divider", raw.border || raw.bg_inset || fb.border);
  setVar("--ti-gold", raw.accent_gold || fb.gold);
  setVar("--ti-gold-bright", fb.bright || raw.accent_gold || fb.gold);
  setVar("--ti-gold-text", fb.bright || raw.accent_gold || fb.gold);
  setVar("--ti-text", raw.text_main || fb.text);
  setVar("--ti-text-soft", raw.text_soft || fb.soft);
  setVar("--ti-text-muted", raw.text_muted || fb.muted);
  setVar("--ti-text-dim", raw.text_dim || raw.text_muted || fb.muted);
  setVar("--ti-green", raw.accent_green || fb.green);
  setVar("--ti-green-bright", raw.accent_green || fb.green);
  setVar("--ti-blue", raw.accent_blue || fb.blue);
  setVar("--ti-red", raw.accent_red || fb.red);

  const ico = document.getElementById("theme-toggle-ico");
  if (ico) ico.textContent = fb.icon || "🌙";
  const lbl = document.getElementById("theme-toggle-lbl");
  if (lbl) lbl.textContent = fb.name || clean;
  const sel = document.getElementById("prof-skin-sel");
  if (sel) sel.value = clean;
  document.querySelectorAll("#skin-picker-menu .skin-picker-opt").forEach(opt => {
    const active = opt.dataset.skinId === clean;
    opt.classList.toggle("active", active);
    opt.setAttribute("aria-checked", String(active));
    const chk = opt.querySelector(".skin-picker-check");
    if (chk) chk.textContent = active ? "✓" : "";
  });
}

function closeSkinPickerMenu() {
  const menu = document.getElementById("skin-picker-menu");
  const trig = document.getElementById("btn-theme-toggle");
  menu?.classList.remove("open");
  trig?.setAttribute("aria-expanded", "false");
}

function renderSkinPickerMenu() {
  const menu = document.getElementById("skin-picker-menu");
  if (!menu) return;
  menu.innerHTML = Object.entries(SKINS_PALETTE).map(([sid, p]) => {
    const active = sid === state.skinId;
    return `
      <button class="skin-picker-opt ${active ? "active" : ""}" data-skin-id="${escapeHtml(sid)}" type="button" role="menuitemradio" aria-checked="${active}">
        <span class="skin-picker-opt-ico" aria-hidden="true">${escapeHtml(p.icon)}</span>
        <span class="skin-picker-opt-lbl">${escapeHtml(p.name)}</span>
        <span class="skin-swatch-pair" aria-hidden="true">
          <span class="skin-swatch-dot" style="background:${escapeHtml(p.bg)}"></span>
          <span class="skin-swatch-dot" style="background:${escapeHtml(p.gold)}"></span>
        </span>
        <span class="skin-picker-check" aria-hidden="true">${active ? "✓" : ""}</span>
      </button>
    `;
  }).join("");
  menu.querySelectorAll("[data-skin-id]").forEach(btn => {
    btn.addEventListener("click", async () => {
      const sid = btn.dataset.skinId;
      const p = SKINS_PALETTE[sid];
      applySkin(sid);
      closeSkinPickerMenu();
      await window.pywebview?.api?.set_skin?.(sid);
      if (p) showToast(`✓ ${p.icon} ${p.name}`);
    });
  });
}

function toggleSkinPickerMenu() {
  const menu = document.getElementById("skin-picker-menu");
  const trig = document.getElementById("btn-theme-toggle");
  if (!menu || !trig) return;
  if (menu.classList.contains("open")) {
    closeSkinPickerMenu();
    return;
  }
  if (!menu.children.length) renderSkinPickerMenu();
  const rect = trig.getBoundingClientRect();
  menu.style.top = `${Math.round(rect.bottom + 6)}px`;
  menu.style.right = `${Math.max(8, Math.round(window.innerWidth - rect.right))}px`;
  menu.classList.add("open");
  trig.setAttribute("aria-expanded", "true");
}

function applyLanguageTexts(lang) {
  const clean = lang === "en" ? "en" : "es";
  window.TTC_LANG = clean;
  document.documentElement.lang = clean;
  const dict = I18N_UI[clean];
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const k = el.dataset.i18n;
    if (dict[k]) el.textContent = dict[k];
  });
  document.querySelectorAll("[data-i18n-html]").forEach(el => {
    const k = el.dataset.i18nHtml;
    if (dict[k]) el.innerHTML = dict[k];
  });
  document.querySelectorAll("[data-i18n-ph]").forEach(el => {
    const k = el.dataset.i18nPh;
    if (dict[k]) el.placeholder = dict[k];
  });
  document.querySelectorAll("[data-prof-lang]").forEach(b => {
    b.classList.toggle("active", b.dataset.profLang === clean);
  });
  const ql = document.getElementById("btn-lang-quick");
  if (ql) ql.textContent = clean.toUpperCase();
  updateProfileLabel();
  if (typeof renderHubBar === "function" && state.activeTab) {
    renderHubBar(state.activeTab, state.activeSubtab);
  }
}

async function setLanguage(lang) {
  const clean = lang === "en" ? "en" : "es";
  applyLanguageTexts(clean);
  await window.pywebview?.api?.set_lang?.(clean);
  if (state.activeTab && state.activeTab !== "command_center") {
    if (state.activeTab === "season_docs") {
      const kbSec = document.getElementById("view-kord_breach");
      if (kbSec) delete kbSec.dataset.mounted;
    }
    await switchTab(state.activeTab, { subtab: state.activeSubtab, recordHistory: false });
  }
  showToast(clean === "en" ? "✓ Interface in English" : "✓ Interfaz en Español");
}

function updateProfileLabel() {
  const btn = document.getElementById("btn-profile-lbl");
  if (btn) btn.textContent = window.TTC_LANG === "en" ? `Profile · Lv.${state.pmcLevel}` : `Perfil · Nv.${state.pmcLevel}`;
}

function syncGameModeUI(mode) {
  const m = String(mode || "pvp").toLowerCase();
  state.gameMode = m;
  window.TTC_GAME_MODE = m;
  document.querySelectorAll(".ti-mode-card[data-game-mode]").forEach(card => {
    card.classList.toggle("active", card.dataset.gameMode === m);
  });
}

function renderCommandCenter(cc) {
  if (!cc) return;
  state.cc = cc;
  if (cc.game_mode) syncGameModeUI(cc.game_mode);
}
window.renderCommandCenter = renderCommandCenter;

/* ================= NAVEGACIÓN ================= */
function getEntryTitle(tabKey, subtab = "") {
  if (tabKey === "command_center") return "Overview";
  if (tabKey === "quests" && subtab === "traders") return "Traders";
  if (tabKey === "quests") return "Quests";
  if (tabKey === "raid_planner") return "Quest Planner";
  if (tabKey === "season_docs") return "Kord Breach (Docs)";
  if (tabKey === "season_2_untar") return "Season 2: UNTAR";
  if (tabKey === "end_of_the_line") return "End of the Line";
  if (tabKey === "lightkeeper") return "Lightkeeper";
  if (tabKey === "icebreaker") return "Icebreaker";
  if (tabKey === "terminal") return "Terminal";
  if (tabKey === "story_quests") return "Main Story";
  if (tabKey === "road_to_kappa") return "Road to Kappa";
  if (tabKey === "pmc_systems" && subtab === "achievements") return "Achievements";
  if (tabKey === "pmc_systems") return "Skills & Mastery";
  if (tabKey === "flea" && subtab === "hideout") return "Hideout";
  if (tabKey === "flea" && subtab === "crafts") return "Crafting";
  if (tabKey === "flea") return "Items";
  if (tabKey === "containers") return "Secure Containers";
  if (tabKey === "weapons" && subtab === "builder") return "Weapon Builder";
  if (tabKey === "weapons") return "Weapons";
  if (tabKey === "ballistics" && subtab === "armor") return "Armour";
  if (tabKey === "ballistics" && subtab === "duel") return "Ammo vs Armour";
  if (tabKey === "ballistics") return "Ammunition";
  if (tabKey === "maps") return "Maps";
  if (tabKey === "bosses") return "Bosses & Enemies";
  return tabKey;
}

const NAV_HUBS = {
  quests_hub: [
    { tab: "quests", subtab: "quests", es: "Quests", en: "Quests" },
    { tab: "raid_planner", subtab: "progression", es: "Quest Planner", en: "Quest Planner" },
    { tab: "road_to_kappa", subtab: "", es: "Road to Kappa", en: "Road to Kappa" },
    { tab: "quests", subtab: "traders", es: "Traders", en: "Traders" },
  ],
  expeditions_hub: [
    { tab: "story_quests", subtab: "", es: "Main Story", en: "Main Story" },
    { tab: "end_of_the_line", subtab: "", es: "End of the Line", en: "End of the Line" },
    { tab: "lightkeeper", subtab: "", es: "Lightkeeper", en: "Lightkeeper" },
    { tab: "icebreaker", subtab: "", es: "Icebreaker", en: "Icebreaker" },
    { tab: "terminal", subtab: "", es: "Terminal", en: "Terminal" },
  ],
  seasons_hub: [
    { tab: "season_2_untar", subtab: "", es: "Season 2: UNTAR & Battle Pass", en: "Season 2: UNTAR & Battle Pass" },
    { tab: "season_docs", subtab: "", es: "Kord Breach (kordmap.wiki)", en: "Kord Breach (kordmap.wiki)" },
  ],
  pmc_hub: [
    { tab: "pmc_systems", subtab: "skills", es: "Skills & Mastery", en: "Skills & Mastery" },
    { tab: "pmc_systems", subtab: "achievements", es: "Achievements", en: "Achievements" },
  ],
  weapons_hub: [
    { tab: "weapons", subtab: "arsenal", es: "Arsenal", en: "Arsenal" },
    { tab: "weapons", subtab: "builder", es: "Weapon Builder", en: "Weapon Builder" },
  ],
  ballistics_hub: [
    { tab: "ballistics", subtab: "matrix", es: "Ammunition", en: "Ammunition" },
    { tab: "ballistics", subtab: "armor", es: "Armour", en: "Armour" },
    { tab: "ballistics", subtab: "duel", es: "Ammo vs Armour", en: "Ammo vs Armour" },
  ],
  economy_hub: [
    { tab: "flea", subtab: "fir", es: "Items FiR", en: "Items FiR" },
    { tab: "containers", subtab: "", es: "Secure Containers", en: "Secure Containers" },
    { tab: "flea", subtab: "hideout", es: "Hideout", en: "Hideout" },
    { tab: "flea", subtab: "crafts", es: "Crafting", en: "Crafting" },
  ],
};

function resolveHubId(resolved, subtab = "") {
  const defaultSub = {
    quests: "quests", weapons: "arsenal", ballistics: "matrix", flea: "fir", pmc_systems: "skills",
  };
  const targetSub = subtab || defaultSub[resolved] || "";
  for (const [hubId, items] of Object.entries(NAV_HUBS)) {
    for (const it of items) {
      if (it.tab === resolved && ((it.subtab || "") === targetSub || !it.subtab)) return hubId;
    }
  }
  return "";
}

function renderHubBar(resolved, subtab = "") {
  const bar = document.getElementById("ti-hub-bar");
  if (!bar) return;
  const hubId = resolveHubId(resolved, subtab);
  if (!hubId || resolved === "command_center") {
    bar.style.display = "none";
    bar.innerHTML = "";
    return;
  }
  const isEn = window.TTC_LANG === "en";
  const defaultSub = {
    quests: "quests", weapons: "arsenal", ballistics: "matrix", flea: "fir", pmc_systems: "skills",
  };
  const targetSub = subtab || defaultSub[resolved] || "";
  const items = NAV_HUBS[hubId] || [];
  bar.style.display = "flex";
  bar.innerHTML = items.map(it => {
    const itSub = it.subtab || "";
    const isActive = it.tab === resolved && (
      itSub === targetSub || (!itSub && !targetSub) || (it.tab === "raid_planner" && resolved === "raid_planner")
    );
    return `<button class="ti-hub-tab ${isActive ? "active" : ""}" type="button" role="tab" aria-selected="${isActive}" data-hub-tab="${escapeHtml(it.tab)}" data-hub-sub="${escapeHtml(itSub)}">${escapeHtml(isEn ? it.en : it.es)}</button>`;
  }).join("");
  bar.querySelectorAll("[data-hub-tab]").forEach(btn => {
    btn.addEventListener("click", () => {
      switchTab(btn.dataset.hubTab, { subtab: btn.dataset.hubSub || "" });
    });
  });
}

function syncSidebarActiveItem(resolved, subtab) {
  const hubId = resolveHubId(resolved, subtab);
  const items = Array.from(document.querySelectorAll(".nav-item[data-tab]"));
  let matched = false;
  for (const btn of items) {
    const isHubMatch = hubId && btn.dataset.hub === hubId;
    const isTabMatch = !hubId && btn.dataset.tab === resolved;
    const active = Boolean(isHubMatch || isTabMatch);
    if (active) matched = true;
    btn.classList.toggle("active", active);
  }
  if (!matched) {
    for (const btn of items) {
      if (btn.dataset.tab === resolved) { btn.classList.add("active"); break; }
    }
  }
}

function updateBreadcrumbBar(tabKey, subtab = "") {
  const isEn = window.TTC_LANG === "en";
  const trail = document.getElementById("ti-breadcrumb-trail");
  const backRow = document.getElementById("ti-back-row");
  const backBtn = document.getElementById("btn-nav-back");
  if (trail) trail.textContent = tabKey === "command_center" ? "" : ` / ${getEntryTitle(tabKey, subtab)}`;
  if (backRow && backBtn) {
    if (state.navHistory.length > 0 && tabKey !== "command_center") {
      const prev = state.navHistory[state.navHistory.length - 1];
      const prevLabel = getEntryTitle(prev.tab, prev.subtab);
      backRow.style.display = "block";
      backBtn.textContent = isEn ? `← Back to ${prevLabel}` : `← Volver a ${prevLabel}`;
    } else {
      backRow.style.display = "none";
    }
  }
}

async function switchTab(tabKey, opts = {}) {
  const aliasMap = {
    quest_tracker: "raid_planner", progression_planner: "raid_planner",
    keys: "flea", medical: "flea", lore: "story_quests",
  };
  let subtab = opts.subtab || "";
  if (tabKey === "quest_tracker" && !subtab) subtab = "route";
  if (tabKey === "progression_planner" && !subtab) subtab = "progression";

  const resolved = aliasMap[tabKey] || tabKey;
  if (opts.recordHistory !== false && state.activeTab && (state.activeTab !== resolved || state.activeSubtab !== subtab)) {
    const last = state.navHistory[state.navHistory.length - 1];
    if (!last || last.tab !== state.activeTab || last.subtab !== state.activeSubtab) {
      state.navHistory.push({ tab: state.activeTab, subtab: state.activeSubtab });
      if (state.navHistory.length > 20) state.navHistory.shift();
    }
  }
  state.activeTab = resolved;
  state.activeSubtab = subtab;

  syncSidebarActiveItem(resolved, subtab);
  updateBreadcrumbBar(resolved, subtab);
  renderHubBar(resolved, subtab);

  const ccSec = document.getElementById("view-command_center");
  const kbSec = document.getElementById("view-kord_breach");
  const dynSec = document.getElementById("view-dynamic");
  const scroll = document.getElementById("content-scroll");
  if (scroll) scroll.scrollTop = 0;

  if (resolved === "command_center") {
    state.navHistory = [];
    updateBreadcrumbBar(resolved, subtab);
    ccSec.style.display = "block";
    if (kbSec) kbSec.style.display = "none";
    dynSec.style.display = "none";
    return;
  }

  if (resolved === "season_docs" && kbSec) {
    ccSec.style.display = "none";
    dynSec.style.display = "none";
    kbSec.style.display = "block";
    if (!kbSec.dataset.mounted && window.TTCViews?.renderSeasonDocsView) {
      kbSec.dataset.mounted = "1";
      await window.TTCViews.renderSeasonDocsView(kbSec);
    }
    return;
  }

  ccSec.style.display = "none";
  if (kbSec) kbSec.style.display = "none";
  dynSec.style.display = "block";
  dynSec.classList.remove("ttc-view-enter");
  dynSec.innerHTML = window.TTCKit?.skeletonHtml ? window.TTCKit.skeletonHtml(3) : `<div style="padding:36px;text-align:center;color:var(--ti-text-muted)">Cargando…</div>`;

  const V = window.TTCViews || {};
  try {
    if (resolved === "raid_planner" && V.renderRaidPlannerView) await V.renderRaidPlannerView(dynSec, subtab || "progression", opts.preloadedRoute || null);
    else if (resolved === "quests") {
      if (subtab === "traders" && V.renderTradersView) await V.renderTradersView(dynSec);
      else if (V.renderQuestsView) await V.renderQuestsView(dynSec);
    } else if (resolved === "lightkeeper" && V.renderLightkeeperView) await V.renderLightkeeperView(dynSec);
    else if (resolved === "icebreaker" && V.renderIcebreakerView) await V.renderIcebreakerView(dynSec);
    else if (resolved === "terminal" && V.renderTerminalView) await V.renderTerminalView(dynSec);
    else if (resolved === "end_of_the_line" && V.renderEndOfTheLineView) await V.renderEndOfTheLineView(dynSec);
    else if (resolved === "season_2_untar" && V.renderSeason2UntarView) await V.renderSeason2UntarView(dynSec);
    else if (resolved === "story_quests" && V.renderStoryView) await V.renderStoryView(dynSec);
    else if (resolved === "road_to_kappa" && V.renderKappaView) await V.renderKappaView(dynSec);
    else if (resolved === "pmc_systems") {
      if (subtab === "achievements" && V.renderAchievementsView) await V.renderAchievementsView(dynSec);
      else if (V.renderSkillsView) await V.renderSkillsView(dynSec);
    } else if (resolved === "flea") {
      if (subtab === "hideout" && V.renderHideoutView) await V.renderHideoutView(dynSec);
      else if (subtab === "crafts" && V.renderCraftingView) await V.renderCraftingView(dynSec);
      else if (V.renderItemsView) await V.renderItemsView(dynSec, subtab || "fir");
    } else if (resolved === "containers" && V.renderContainersView) await V.renderContainersView(dynSec);
    else if (resolved === "weapons") {
      if (subtab === "builder" && V.renderWeaponBuilderView) await V.renderWeaponBuilderView(dynSec, opts.weaponId || "");
      else if (V.renderWeaponsView) await V.renderWeaponsView(dynSec);
    } else if (resolved === "ballistics") {
      if (subtab === "armor" && V.renderArmourView) await V.renderArmourView(dynSec);
      else if (subtab === "duel" && V.renderAmmoVsArmourView) await V.renderAmmoVsArmourView(dynSec, opts.ammoName || "");
      else if (V.renderAmmunitionView) await V.renderAmmunitionView(dynSec);
    } else if (resolved === "maps" && V.renderMapsView) await V.renderMapsView(dynSec);
    else if (resolved === "bosses" && V.renderBossesView) await V.renderBossesView(dynSec);
    void dynSec.offsetWidth;
    dynSec.classList.add("ttc-view-enter");
  } catch (err) {
    console.error("View render error:", err);
    dynSec.innerHTML = `<div class="ti-panel" style="color:var(--ti-red)">Error cargando vista: ${escapeHtml(err?.message || err)}</div>`;
  }
}
window.switchTab = switchTab;

/* ================= PATCH NOTES, UPDATER, SPOTLIGHT & LIGHTBOX ================= */
function closeTopModal() {
  const lb = document.getElementById("modal-lightbox");
  if (lb && lb.classList.contains("open")) {
    lb.classList.remove("open");
    return;
  }
  const open = Array.from(document.querySelectorAll(".modal-backdrop.open"));
  if (open.length) {
    open[open.length - 1].classList.remove("open");
    return;
  }
  if (window.TTCKit?.isDrawerOpen?.()) {
    window.TTCKit.closeDrawer();
  }
}

function closeModals() {
  document.querySelectorAll(".modal-backdrop").forEach(m => m.classList.remove("open"));
  window.TTCKit?.closeDrawer?.();
}

async function openPatchNotesModal() {
  const modal = document.getElementById("modal-patch-notes");
  const body = document.getElementById("pn-body");
  if (!modal || !body) return;
  modal.classList.add("open");
  body.innerHTML = `<div style="padding:24px;text-align:center;color:var(--ti-text-muted)">Cargando historial de versiones…</div>`;
  const notes = await window.pywebview?.api?.get_patch_notes?.(window.TTC_LANG || "es");
  if (!notes || !notes.length) {
    body.innerHTML = `<div class="ti-subcard">No hay notas de versión disponibles.</div>`;
    return;
  }
  body.innerHTML = notes.map(n => `
    <div class="ti-subcard">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
        <div style="display:flex;align-items:center;gap:8px">
          <span class="ti-badge gold">v${escapeHtml(n.version || "")}</span>
          <strong style="font-size:14.5px;color:var(--ti-text)">${escapeHtml(n.title || "")}</strong>
        </div>
        <span style="font-size:12px;color:var(--ti-text-dim)">${escapeHtml(n.date || "")}</span>
      </div>
      ${(n.highlights || n.changes || []).length ? `
        <ul style="margin:4px 0 0 18px;font-size:12.5px;color:var(--ti-text-soft);line-height:1.55">
          ${(n.highlights || n.changes || []).map(c => `<li>${escapeHtml(c)}</li>`).join("")}
        </ul>
      ` : ""}
    </div>
  `).join("");
}

async function openUpdateModal() {
  const modal = document.getElementById("modal-update");
  const body = document.getElementById("upd-body");
  if (!modal || !body) return;
  modal.classList.add("open");
  body.innerHTML = `<div style="padding:24px;text-align:center;color:var(--ti-text-muted)">Consultando GitHub Releases…</div>`;
  const res = await window.pywebview?.api?.check_github_update?.();
  if (!res || res.error) {
    body.innerHTML = `
      <div class="ti-subcard">
        <strong style="color:var(--ti-red)">No se pudo consultar GitHub</strong>
        <div style="font-size:12.5px;color:var(--ti-text-muted)">${escapeHtml(res?.error || "Revisá tu conexión a internet e intentá nuevamente.")}</div>
      </div>
      <div style="display:flex;justify-content:flex-end">
        <button class="ti-btn-dark" id="upd-open-gh" type="button">Abrir GitHub Releases ↗</button>
      </div>
    `;
    body.querySelector("#upd-open-gh")?.addEventListener("click", () => {
      window.pywebview?.api?.open_external_url?.("https://github.com/Patoma89/TarkovScope/releases");
    });
    return;
  }

  if (res.has_update || res.available) {
    document.getElementById("btn-update-gh")?.classList.add("update-hit");
    body.innerHTML = `
      <div class="ti-subcard" style="border-color:var(--ti-gold)">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px">
          <strong style="color:var(--ti-gold);font-size:15px">Nueva versión disponible: ${escapeHtml(res.latest_tag || res.latest_version || "")}</strong>
          <span class="ti-badge gold">Actual: v${escapeHtml(res.current_version || "")}</span>
        </div>
        <div style="font-size:12.5px;color:var(--ti-text-soft);white-space:pre-line;line-height:1.5;max-height:220px;overflow-y:auto">${escapeHtml(res.notes || res.body || "Mejoras y correcciones en GitHub.")}</div>
      </div>
      <div style="display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap">
        ${res.installer_url ? `<button class="ti-btn-gold" id="upd-install-btn" type="button">Descargar e Instalar (.exe)</button>` : ""}
        <button class="ti-btn-dark" id="upd-release-btn" type="button">Ver Release en GitHub ↗</button>
      </div>
    `;
    body.querySelector("#upd-install-btn")?.addEventListener("click", async () => {
      showToast("Descargando instalador…");
      const r = await window.pywebview?.api?.download_and_launch_update?.(res.installer_url, res.installer_name || "TTC_Setup.exe");
      showToast(r?.ok ? "✓ Instalador ejecutado" : `Error: ${r?.error || ""}`);
    });
    body.querySelector("#upd-release-btn")?.addEventListener("click", () => {
      window.pywebview?.api?.open_external_url?.(res.release_url || "https://github.com/Patoma89/TarkovScope/releases");
    });
  } else {
    body.innerHTML = `
      <div class="ti-subcard">
        <strong style="color:var(--ti-green)">✓ TTC está actualizado</strong>
        <div style="font-size:13px;color:var(--ti-text-soft)">Tenés la última versión instalada (<strong>v${escapeHtml(res.current_version || state.bootstrap?.version || "")}</strong>).</div>
      </div>
      <div style="display:flex;justify-content:flex-end">
        <button class="ti-btn-dark" id="upd-open-gh" type="button">Ver Releases en GitHub ↗</button>
      </div>
    `;
    body.querySelector("#upd-open-gh")?.addEventListener("click", () => {
      window.pywebview?.api?.open_external_url?.("https://github.com/Patoma89/TarkovScope/releases");
    });
  }
}

/* ================= COMMAND PALETTE PRO (CTRL+K) ================= */
const CMD_RECENTS_KEY = "ttc_cmd_recents_v1";
let cmdItems = [];
let cmdSelectedIdx = 0;

function _getCmdRecents() {
  try {
    const raw = JSON.parse(localStorage.getItem(CMD_RECENTS_KEY) || "[]");
    return Array.isArray(raw) ? raw.slice(0, 5) : [];
  } catch (_e) {
    return [];
  }
}

function _pushCmdRecent(entry) {
  try {
    const cur = _getCmdRecents().filter(x => x.title !== entry.title);
    cur.unshift({ title: entry.title, subtitle: entry.subtitle || "", category: entry.category || "DB", badge_color: entry.badge_color || "#394237", tab: entry.tab || "command_center", subtab: entry.subtab || "" });
    localStorage.setItem(CMD_RECENTS_KEY, JSON.stringify(cur.slice(0, 5)));
  } catch (_e) {}
}

function _getQuickActions() {
  const isEn = window.TTC_LANG === "en";
  return [
    { id: "act_pvp", kind: "action", category: isEn ? "MODE" : "MODO", badge_color: "#91ad7b", title: isEn ? "Switch profile to PvP" : "Cambiar perfil a PvP", subtitle: "PvP Permanente", run: async () => { const r = await window.pywebview?.api?.set_game_mode?.("pvp"); if (r?.ok) { syncGameModeUI("pvp"); if (r.command_center) renderCommandCenter(r.command_center); if (state.activeTab !== "command_center") switchTab(state.activeTab, { subtab: state.activeSubtab, recordHistory: false }); showToast("✓ Perfil: PVP"); } } },
    { id: "act_pve", kind: "action", category: isEn ? "MODE" : "MODO", badge_color: "#a9c8df", title: isEn ? "Switch profile to PvE" : "Cambiar perfil a PvE", subtitle: "PvE Permanente", run: async () => { const r = await window.pywebview?.api?.set_game_mode?.("pve"); if (r?.ok) { syncGameModeUI("pve"); if (r.command_center) renderCommandCenter(r.command_center); if (state.activeTab !== "command_center") switchTab(state.activeTab, { subtab: state.activeSubtab, recordHistory: false }); showToast("✓ Perfil: PVE"); } } },
    { id: "act_seasonal", kind: "action", category: isEn ? "MODE" : "MODO", badge_color: "#d7b981", title: isEn ? "Switch profile to Seasonal" : "Cambiar perfil a Seasonal", subtitle: "UNTAR Control (S2)", run: async () => { const r = await window.pywebview?.api?.set_game_mode?.("seasonal"); if (r?.ok) { syncGameModeUI("seasonal"); if (r.command_center) renderCommandCenter(r.command_center); if (state.activeTab !== "command_center") switchTab(state.activeTab, { subtab: state.activeSubtab, recordHistory: false }); showToast("✓ Perfil: SEASONAL"); } } },
    { id: "act_eotl", kind: "action", category: "1.4", badge_color: "#d96b6b", title: isEn ? "Go to End of the Line (Povodyr)" : "Abrir End of the Line (Povodyr)", subtitle: "The Guiding Hand · Patch 1.4.0.0", run: () => switchTab("end_of_the_line") },
    { id: "act_s2", kind: "action", category: "1.4", badge_color: "#38bdf8", title: isEn ? "Go to Season 2: UNTAR Control" : "Abrir Season 2: UNTAR Control", subtitle: "Modifiers · GPS Navigator · Battle Pass", run: () => switchTab("season_2_untar") },
    { id: "act_docs", kind: "action", category: "DOCS", badge_color: "#c2b28b", title: isEn ? "Go to Kord Breach Docs Map" : "Abrir Mapa de Documentos (Kord Breach)", subtitle: "kordmap.wiki · Offline Guide", run: () => switchTab("season_docs") },
    { id: "act_raid_hud", kind: "action", category: "HUD", badge_color: "#c2b28b", title: isEn ? "Toggle Compact In-Raid HUD" : "Alternar Modo In-Raid Compacto", subtitle: "Ctrl+Shift+R", run: () => window.TTCRaidHUD?.toggle?.() },
    { id: "act_sidebar", kind: "action", category: "UI", badge_color: "#576055", title: isEn ? "Toggle Sidebar Rail" : "Colapsar / expandir barra lateral", subtitle: "Ctrl+B", run: () => toggleSidebarCollapsed() },
    { id: "act_theme", kind: "action", category: "UI", badge_color: "#576055", title: isEn ? "Toggle Light / Dark Theme" : "Alternar tema Claro / Oscuro", subtitle: "Tarkov Index Dark / Light", run: () => document.getElementById("btn-theme-toggle")?.click() },
    { id: "act_builder", kind: "action", category: "NAV", badge_color: "#8c6d2c", title: isEn ? "Go to Weapon Builder" : "Abrir Weapon Builder", subtitle: "Modding Studio", run: () => switchTab("weapons", { subtab: "builder" }) },
    { id: "act_planner", kind: "action", category: "NAV", badge_color: "#8c6d2c", title: isEn ? "Go to Quest Planner" : "Abrir Quest Planner", subtitle: "Rutas óptimas", run: () => switchTab("raid_planner") },
    { id: "act_ammo", kind: "action", category: "NAV", badge_color: "#d96b6b", title: isEn ? "Go to Ammunition & Scatter Chart" : "Abrir Munición y Gráfico Balístico", subtitle: "Daño vs Penetración", run: () => switchTab("ballistics", { subtab: "matrix" }) },
    { id: "act_maps", kind: "action", category: "NAV", badge_color: "#2f658c", title: isEn ? "Go to Tactical Maps" : "Abrir Mapas Tácticos", subtitle: "Extracciones y Pines", run: () => switchTab("maps") },
    { id: "act_bosses", kind: "action", category: "NAV", badge_color: "#b83d3d", title: isEn ? "Go to Bosses & Cultist Clock" : "Abrir Bosses y Reloj Cultistas", subtitle: "PvP / PvE / Seasonal", run: () => switchTab("bosses") },
    { id: "act_sync", kind: "action", category: "DATA", badge_color: "#3f6f36", title: isEn ? "Sync Local Cache" : "Sincronizar Caché Local", subtitle: "tarkov.dev + eftboss", run: () => document.getElementById("prof-sync")?.click() },
  ];
}

function _renderCmdList(groups) {
  const container = document.getElementById("spotlight-results");
  if (!container) return;
  cmdItems = [];
  let html = "";
  for (const grp of groups) {
    if (!grp.items.length) continue;
    html += `<div class="cmd-group-label">${escapeHtml(grp.label)}</div>`;
    for (const item of grp.items) {
      const idx = cmdItems.length;
      cmdItems.push(item);
      html += `
        <div class="search-row ${idx === cmdSelectedIdx ? "is-selected" : ""}" data-cmd-idx="${idx}">
          <span class="search-cat" style="background:${escapeHtml(item.badge_color || "#394237")}">${escapeHtml(item.category || "DB")}</span>
          <div style="flex:1;min-width:0">
            <div style="font-size:13.5px;font-weight:700;color:var(--ti-text)">${escapeHtml(item.title)}</div>
            <div style="font-size:11.5px;color:var(--ti-text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(item.subtitle || "")}</div>
          </div>
          <span style="font-size:11px;color:var(--ti-text-subtle)">↵</span>
        </div>
      `;
    }
  }
  if (!cmdItems.length) {
    container.innerHTML = `<div style="padding:24px;text-align:center;color:var(--ti-text-muted)">Sin resultados. Probá con otro término o escribí <strong>&gt;</strong> para ver acciones.</div>`;
    return;
  }
  if (cmdSelectedIdx >= cmdItems.length) cmdSelectedIdx = 0;
  container.innerHTML = html;
  container.querySelectorAll(".search-row").forEach(row => {
    const idx = Number(row.dataset.cmdIdx);
    row.addEventListener("mouseenter", () => {
      cmdSelectedIdx = idx;
      _syncCmdSelection(false);
    });
    row.addEventListener("click", () => _executeCmdIndex(idx));
  });
}

function _syncCmdSelection(scrollInto = true) {
  const container = document.getElementById("spotlight-results");
  if (!container) return;
  container.querySelectorAll(".search-row").forEach((el, i) => {
    const sel = i === cmdSelectedIdx;
    el.classList.toggle("is-selected", sel);
    if (sel && scrollInto) el.scrollIntoView({ block: "nearest" });
  });
}

function _executeCmdIndex(idx) {
  const item = cmdItems[idx];
  if (!item) return;
  closeModals();
  if (item.kind === "action" && typeof item.run === "function") {
    item.run();
    return;
  }
  _pushCmdRecent(item);
  switchTab(item.tab || "command_center", { subtab: item.subtab || "" });
}

function openSpotlight() {
  const modal = document.getElementById("modal-spotlight");
  const input = document.getElementById("spotlight-input");
  if (!modal || !input) return;
  modal.classList.add("open");
  input.value = "";
  cmdSelectedIdx = 0;
  runSpotlightSearch("");
  input.focus();
}

async function runSpotlightSearch(q) {
  const raw = String(q || "").trim();
  const isActionMode = raw.startsWith(">");
  const needle = (isActionMode ? raw.slice(1) : raw).trim().toLowerCase();
  const isEn = window.TTC_LANG === "en";

  const actions = _getQuickActions().filter(a => !needle || `${a.title} ${a.subtitle} ${a.category}`.toLowerCase().includes(needle));
  if (!raw || isActionMode) {
    const groups = [];
    if (!raw) {
      const recents = _getCmdRecents();
      if (recents.length) groups.push({ label: isEn ? "RECENT" : "RECIENTES", items: recents });
    }
    groups.push({ label: isEn ? "QUICK ACTIONS" : "ACCIONES RÁPIDAS", items: actions });
    cmdSelectedIdx = 0;
    _renderCmdList(groups);
    return;
  }

  const dbResults = raw.length >= 2 ? (await window.pywebview?.api?.global_search?.(raw)) || [] : [];
  const groups = [];
  if (actions.length) groups.push({ label: isEn ? "QUICK ACTIONS" : "ACCIONES RÁPIDAS", items: actions.slice(0, 5) });
  if (dbResults.length) {
    const byCat = new Map();
    for (const r of dbResults) {
      const k = r.category || "DB";
      if (!byCat.has(k)) byCat.set(k, []);
      byCat.get(k).push(r);
    }
    for (const [label, items] of byCat.entries()) {
      groups.push({ label, items });
    }
  }
  cmdSelectedIdx = 0;
  _renderCmdList(groups);
}

/* ================= LIGHTBOX SMART PAN/ZOOM ================= */
(function setupLightbox() {
  let pz = null;
  let stageAbort = null;
  window.openImageLightbox = function (src, title = "Mapa", subtitle = "", overlayHtml = "") {
    const modal = document.getElementById("modal-lightbox");
    const img = document.getElementById("lightbox-img");
    const overlay = document.getElementById("lightbox-overlay");
    const stage = document.getElementById("lightbox-stage");
    const canvas = document.getElementById("lightbox-canvas");
    if (!modal || !img || !src) return;
    img.src = src;
    if (overlay) overlay.innerHTML = overlayHtml || "";
    document.getElementById("lightbox-title").textContent = title;
    document.getElementById("lightbox-sub").textContent = subtitle;
    modal.classList.add("open");

    if (stageAbort) stageAbort.abort();
    stageAbort = new AbortController();
    if (stage && canvas && window.TTCKit?.attachSmartPanZoom) {
      pz = window.TTCKit.attachSmartPanZoom(stage, canvas, {
        initialZoom: 1,
        minZoom: 0.45,
        maxZoom: 4.5,
        signal: stageAbort.signal,
      });
    } else if (canvas) {
      canvas.style.transform = "translate(0px, 0px) scale(1)";
    }
  };
  window.addEventListener("DOMContentLoaded", () => {
    document.getElementById("lightbox-zoom-in")?.addEventListener("click", () => pz?.zoomIn?.());
    document.getElementById("lightbox-zoom-out")?.addEventListener("click", () => pz?.zoomOut?.());
    document.getElementById("lightbox-zoom-reset")?.addEventListener("click", () => pz?.reset?.(1, true));
    document.getElementById("lightbox-close")?.addEventListener("click", closeTopModal);
    window.addEventListener("keydown", (e) => {
      const lb = document.getElementById("modal-lightbox");
      if (!lb || !lb.classList.contains("open")) return;
      if (e.key === "+" || e.key === "=") pz?.zoomIn?.();
      else if (e.key === "-") pz?.zoomOut?.();
      else if (e.key === "0") pz?.reset?.(1, true);
    });
  });
})();

/* ================= SIDEBAR & VENTANA FRAMELESS ================= */
function applySidebarCollapsed(collapsed) {
  state.sidebarCollapsed = Boolean(collapsed);
  document.getElementById("app-shell")?.classList.toggle("sidebar-collapsed", state.sidebarCollapsed);
}

async function toggleSidebarCollapsed() {
  applySidebarCollapsed(!state.sidebarCollapsed);
  await window.pywebview?.api?.set_sidebar_collapsed?.(state.sidebarCollapsed);
}

function updateMaximizeIcon(isMax) {
  state.maximized = Boolean(isMax);
  document.getElementById("app-shell")?.classList.toggle("is-maximized", state.maximized);
  const svg = document.getElementById("icon-win-max");
  const btn = document.getElementById("btn-win-max");
  if (btn) btn.title = state.maximized ? "Restaurar" : "Maximizar";
  if (!svg) return;
  if (state.maximized) {
    svg.innerHTML = `<path d="M3.5 3.5V1.5h7v7h-2" stroke="currentColor" stroke-width="1.1" fill="none"/><rect x="1.5" y="3.5" width="7" height="7" stroke="currentColor" stroke-width="1.15" fill="none"/>`;
  } else {
    svg.innerHTML = `<rect x="1.5" y="1.5" width="9" height="9" stroke="currentColor" stroke-width="1.15" fill="none"/>`;
  }
}

/* ================= ARRANQUE & EVENTOS ================= */
async function hydrateApp() {
  if (!window.pywebview?.api?.get_bootstrap) return;
  const boot = await window.pywebview.api.get_bootstrap();
  state.bootstrap = boot;
  state.pmcLevel = Number(boot.pmc_level || 1);
  state.alwaysOnTop = Boolean(boot.always_on_top);
  state.frameless = Boolean(boot.frameless);
  document.getElementById("app-shell")?.classList.toggle("is-frameless", state.frameless);
  updateMaximizeIcon(Boolean(boot.maximized));
  applySidebarCollapsed(Boolean(boot.sidebar_collapsed));
  applySkin(boot.skin_id || "tarkov_index_dark");
  applyLanguageTexts(boot.lang || "es");
  if (boot.command_center) renderCommandCenter(boot.command_center);
  if (boot.game_mode) syncGameModeUI(boot.game_mode);

  const lvlInp = document.getElementById("prof-pmc-lvl");
  if (lvlInp) lvlInp.value = state.pmcLevel;
  const onTopBtn = document.getElementById("prof-ontop");
  if (onTopBtn) { onTopBtn.textContent = state.alwaysOnTop ? "ON" : "OFF"; onTopBtn.classList.toggle("active", state.alwaysOnTop); }

  const skinSel = document.getElementById("prof-skin-sel");
  if (skinSel && boot.skins_meta) {
    skinSel.innerHTML = (Array.isArray(boot.skins_meta) ? boot.skins_meta : Object.entries(boot.skins_meta).map(([id, m]) => ({ id, ...m })))
      .filter(m => SKINS_PALETTE[m.id])
      .map(m => {
        const cleanLbl = String(m.label || m.name || m.id).replace(/tarkovindex/ig, "TTC");
        return `<option value="${escapeHtml(m.id)}">${escapeHtml(cleanLbl)}</option>`;
      })
      .join("");
    skinSel.value = state.skinId;
  }
  renderSkinPickerMenu();
}

function bindEvents() {
  document.querySelectorAll(".nav-item[data-tab], .brand-home-btn[data-tab]").forEach(btn => {
    const lbl = btn.querySelector(".nav-label")?.textContent?.trim();
    if (lbl && !btn.title) btn.title = lbl;
    btn.addEventListener("click", () => switchTab(btn.dataset.tab, { subtab: btn.dataset.subtab || "" }));
  });
  document.getElementById("btn-sidebar-toggle")?.addEventListener("click", toggleSidebarCollapsed);
  document.getElementById("btn-raid-hud")?.addEventListener("click", () => window.TTCRaidHUD?.toggle?.());
  document.getElementById("btn-win-min")?.addEventListener("click", () => window.pywebview?.api?.window_minimize?.());
  document.getElementById("btn-win-max")?.addEventListener("click", async () => {
    const r = await window.pywebview?.api?.window_toggle_maximize?.();
    if (r?.ok) updateMaximizeIcon(r.maximized);
  });
  document.getElementById("btn-win-close")?.addEventListener("click", () => window.pywebview?.api?.window_close?.());
  document.getElementById("win-drag-spacer")?.addEventListener("dblclick", async () => {
    if (!state.frameless) return;
    const r = await window.pywebview?.api?.window_toggle_maximize?.();
    if (r?.ok) updateMaximizeIcon(r.maximized);
  });
  document.querySelectorAll(".ti-db-card[data-goto], [data-goto]").forEach(btn => {
    btn.addEventListener("click", () => switchTab(btn.dataset.goto, { subtab: btn.dataset.subtab || "" }));
  });
  document.getElementById("btn-scroll-browse")?.addEventListener("click", () => {
    document.getElementById("ti-browse-section")?.scrollIntoView({ behavior: "smooth" });
  });
  document.getElementById("btn-nav-back")?.addEventListener("click", () => {
    if (!state.navHistory.length) { switchTab("command_center"); return; }
    const prev = state.navHistory.pop();
    switchTab(prev.tab, { subtab: prev.subtab, recordHistory: false });
  });

  document.querySelectorAll(".ti-mode-card[data-game-mode]").forEach(card => {
    card.addEventListener("click", async () => {
      const m = card.dataset.gameMode;
      const res = await window.pywebview?.api?.set_game_mode?.(m);
      if (res?.ok) {
        syncGameModeUI(res.game_mode);
        if (res.command_center) renderCommandCenter(res.command_center);
        if (state.activeTab !== "command_center") {
          await switchTab(state.activeTab, { subtab: state.activeSubtab, recordHistory: false });
        }
        showToast(`✓ Perfil: ${res.game_mode.toUpperCase()}`);
      }
    });
  });

  document.getElementById("hud-raid-clock")?.addEventListener("click", () => {
    switchTab("bosses");
  });
  document.getElementById("btn-lang-quick")?.addEventListener("click", () => {
    setLanguage(window.TTC_LANG === "en" ? "es" : "en");
  });
  document.querySelectorAll("[data-prof-lang]").forEach(btn => {
    btn.addEventListener("click", () => setLanguage(btn.dataset.profLang));
  });

  document.getElementById("btn-theme-toggle")?.addEventListener("click", (e) => {
    e.stopPropagation();
    toggleSkinPickerMenu();
  });
  document.addEventListener("click", (e) => {
    const menu = document.getElementById("skin-picker-menu");
    if (!menu?.classList.contains("open")) return;
    if (!menu.contains(e.target) && !document.getElementById("btn-theme-toggle")?.contains(e.target)) {
      closeSkinPickerMenu();
    }
  });
  window.addEventListener("resize", closeSkinPickerMenu);

  document.getElementById("prof-skin-sel")?.addEventListener("change", async (e) => {
    applySkin(e.target.value);
    await window.pywebview?.api?.set_skin?.(e.target.value);
    showToast("✓ Skin aplicada");
  });

  document.getElementById("prof-pmc-lvl")?.addEventListener("change", async (e) => {
    const res = await window.pywebview?.api?.set_pmc_level?.(Number(e.target.value));
    if (res?.ok) { state.pmcLevel = res.pmc_level; updateProfileLabel(); }
  });

  document.getElementById("prof-ontop")?.addEventListener("click", async () => {
    const res = await window.pywebview?.api?.toggle_always_on_top?.();
    if (res?.ok) {
      state.alwaysOnTop = Boolean(res.always_on_top);
      const b = document.getElementById("prof-ontop");
      if (b) { b.textContent = state.alwaysOnTop ? "ON" : "OFF"; b.classList.toggle("active", state.alwaysOnTop); }
    }
  });

  document.getElementById("prof-sync")?.addEventListener("click", async () => {
    const syncBtn = document.getElementById("prof-sync");
    if (syncBtn) syncBtn.disabled = true;
    showToast("Sincronizando caché local…");
    try {
      const res = await window.pywebview?.api?.sync_data?.();
      if (res?.command_center) renderCommandCenter(res.command_center);
      showToast(res?.ok ? "✓ Caché sincronizada" : "Sin conexión ahora");
    } catch (_err) {
      showToast("⚠️ Error de red durante la sincronización");
    } finally {
      if (syncBtn) syncBtn.disabled = false;
    }
  });

  document.getElementById("prof-export")?.addEventListener("click", async () => {
    const res = await window.pywebview?.api?.export_profile_json?.();
    if (res?.ok) showToast(`✓ Respaldo guardado`);
  });

  document.querySelectorAll("[data-social]").forEach(btn => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.social;
      const socials = state.bootstrap?.socials || {
        twitch: "https://www.twitch.tv/patoma89",
        youtube: "https://www.youtube.com/@Patoma89",
        discord: "https://discord.gg/Zbc7n7PgKb",
      };
      if (socials[k]) window.pywebview?.api?.open_external_url?.(socials[k]);
    });
  });

  document.getElementById("btn-open-profile")?.addEventListener("click", () => document.getElementById("modal-profile")?.classList.add("open"));
  document.getElementById("profile-close")?.addEventListener("click", closeModals);
  document.getElementById("btn-nav-patch-notes")?.addEventListener("click", openPatchNotesModal);
  document.getElementById("card-patch-notes")?.addEventListener("click", openPatchNotesModal);
  document.getElementById("pn-close")?.addEventListener("click", closeModals);
  document.getElementById("btn-update-gh")?.addEventListener("click", openUpdateModal);
  document.getElementById("upd-close")?.addEventListener("click", closeModals);
  document.getElementById("btn-open-search")?.addEventListener("click", openSpotlight);
  document.getElementById("spotlight-close")?.addEventListener("click", closeModals);
  document.getElementById("spotlight-input")?.addEventListener("input", (e) => {
    clearTimeout(state.searchDebounce);
    state.searchDebounce = setTimeout(() => runSpotlightSearch(e.target.value), 120);
  });
  document.getElementById("spotlight-input")?.addEventListener("keydown", (e) => {
    if (!cmdItems.length) return;
    if (e.key === "ArrowDown") { e.preventDefault(); cmdSelectedIdx = (cmdSelectedIdx + 1) % cmdItems.length; _syncCmdSelection(true); }
    else if (e.key === "ArrowUp") { e.preventDefault(); cmdSelectedIdx = (cmdSelectedIdx - 1 + cmdItems.length) % cmdItems.length; _syncCmdSelection(true); }
    else if (e.key === "Enter") { e.preventDefault(); _executeCmdIndex(cmdSelectedIdx); }
  });

  document.querySelectorAll(".modal-backdrop").forEach(bd => {
    bd.addEventListener("click", (e) => { if (e.target === bd) bd.classList.remove("open"); });
  });
  window.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); openSpotlight(); }
    else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "b") { e.preventDefault(); toggleSidebarCollapsed(); }
    else if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key.toLowerCase() === "r") { e.preventDefault(); window.TTCRaidHUD?.toggle?.(); }
    else if (e.key === "Escape") { closeSkinPickerMenu(); closeTopModal(); }
  });
}

window.computeTarkovRaidClock = function (nowMs = Date.now()) {
  const MULT = 7;
  const MSK_OFFSET = 3 * 3600 * 1000;
  const RIGHT_OFFSET = 12 * 3600 * 1000;
  const DAY = 24 * 3600 * 1000;

  const modDay = (v) => ((v % DAY) + DAY) % DAY;
  const fmt = (ms) => {
    const totalSec = Math.floor(ms / 1000) % 86400;
    const h = Math.floor(totalSec / 3600);
    const m = Math.floor((totalSec % 3600) / 60);
    const s = totalSec % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return {
      h, m, s,
      time: `${pad(h)}:${pad(m)}:${pad(s)}`,
      short: `${pad(h)}:${pad(m)}`,
      isNight: h >= 22 || h < 7,
      isTerminal: h >= 21 || h < 6,
    };
  };

  const tarkovMs = Math.floor(nowMs * MULT);
  const leftMs = modDay(tarkovMs + MSK_OFFSET);
  const rightMs = modDay(leftMs + RIGHT_OFFSET);
  const left = fmt(leftMs);
  const right = fmt(rightMs);

  const cultistsActive = left.isNight || right.isNight;
  const activeSlot = left.isNight ? "left" : (right.isNight ? "right" : "none");
  let remTarkovMs = 0;
  if (cultistsActive) {
    const activeMs = left.isNight ? leftMs : rightMs;
    remTarkovMs = modDay(7 * 3600 * 1000 - activeMs);
  } else {
    remTarkovMs = Math.min(modDay(22 * 3600 * 1000 - leftMs), modDay(22 * 3600 * 1000 - rightMs));
  }
  const nextChangeSec = Math.max(0, Math.round(remTarkovMs / (1000 * MULT)));
  const mins = Math.floor(nextChangeSec / 60);
  const remS = nextChangeSec % 60;
  const hrs = Math.floor(mins / 60);
  const remM = mins % 60;
  const nextChangeLabel = hrs > 0
    ? `${hrs}h ${String(remM).padStart(2, "0")}m`
    : (mins > 0 ? `${mins}m ${String(remS).padStart(2, "0")}s` : `${remS}s`);

  return {
    leftShort: left.short,
    leftTime: left.time,
    leftIsNight: left.isNight,
    leftIsTerminal: left.isTerminal,
    rightShort: right.short,
    rightTime: right.time,
    rightIsNight: right.isNight,
    rightIsTerminal: right.isTerminal,
    cultistsActive,
    activeSlot,
    nextChangeSec,
    nextChangeLabel,
    terminalWindowActive: left.isTerminal || right.isTerminal,
  };
};

function updateGlobalRaidClock() {
  const slotsEl = document.getElementById("hud-clock-slots");
  const badgeEl = document.getElementById("hud-cultist-badge");
  const btnEl = document.getElementById("hud-raid-clock");
  if (!slotsEl || !badgeEl || !btnEl) return;

  const clk = window.computeTarkovRaidClock(Date.now());
  const isEn = window.TTC_LANG === "en";
  slotsEl.textContent = `${clk.leftIsNight ? "🌙" : "☀️"} ${clk.leftShort} · ${clk.rightIsNight ? "🌙" : "☀️"} ${clk.rightShort}`;
  badgeEl.classList.toggle("is-active", clk.cultistsActive);
  badgeEl.classList.toggle("is-off", !clk.cultistsActive);
  badgeEl.textContent = clk.cultistsActive
    ? (isEn ? `🕯️ Cultists ON · ${clk.nextChangeLabel}` : `🕯️ Cultistas ON · ${clk.nextChangeLabel}`)
    : (isEn ? `🕯️ Cultists OFF · ${clk.nextChangeLabel}` : `🕯️ Cultistas OFF · ${clk.nextChangeLabel}`);
  btnEl.title = isEn
    ? `Tarkov In-Raid Clocks (${clk.leftTime} / ${clk.rightTime}). Cultists window: 22:00–07:00 (Night Factory is always 03:00). Click to view Bosses.`
    : `Relojes In-Raid Tarkov (${clk.leftTime} / ${clk.rightTime}). Ventana Cultistas: 22:00–07:00 (Night Factory siempre 03:00). Clic para ir a Bosses.`;
}

window.addEventListener("DOMContentLoaded", () => {
  applySkin(state.skinId);
  applyLanguageTexts("es");
  bindEvents();
  updateGlobalRaidClock();
  setInterval(updateGlobalRaidClock, 1000);
  if (window.pywebview?.api) hydrateApp();
  else window.addEventListener("pywebviewready", hydrateApp, { once: true });
});
