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

const SKINS_PALETTE = {
  tarkov_index_dark:  { mode: "dark",  gold: "#d7b981", bright: "#e8cf9d", hover: "#242c21", bg: "#101210", shell: "#161916", card: "#191e19", inset: "#121612", border: "#252d25", borderStrong: "#394237", text: "#f2f4f0", soft: "#d6dbd3", muted: "#a6aea3", green: "#91ad7b", blue: "#a9c8df", red: "#d96b6b" },
  tarkov_index_light: { mode: "light", gold: "#8c6d2c", bright: "#75581d", hover: "#e4eadf", bg: "#f3f5f1", shell: "#eaede7", card: "#ffffff", inset: "#f7f8f5", border: "#d8ddd3", borderStrong: "#c3cbbd", text: "#171a16", soft: "#2c312b", muted: "#586056", green: "#3f6f36", blue: "#2f658c", red: "#b83d3d" },
  tarkov_classic:     { mode: "dark",  gold: "#c8b07e", bright: "#e2ca96", hover: "#2b2f24", bg: "#161813", shell: "#1c1f18", card: "#23271e", inset: "#131510", border: "#32372b", borderStrong: "#454c3c", text: "#f1f3ec", soft: "#d4d8cc", muted: "#9ea494", green: "#8cb06e", blue: "#8db7d2", red: "#d96b6b" },
  labs_nvg:           { mode: "dark",  gold: "#4ade80", bright: "#86efac", hover: "#112a1d", bg: "#07100c", shell: "#0a1711", card: "#0e2017", inset: "#060d09", border: "#153625", borderStrong: "#1f5238", text: "#e6faee", soft: "#b9ebd0", muted: "#76b896", green: "#4ade80", blue: "#38bdf8", red: "#f87171" },
  tactical_slate:     { mode: "dark",  gold: "#d4b886", bright: "#ead2a4", hover: "#26303d", bg: "#0f141b", shell: "#141b24", card: "#1a222d", inset: "#0c1016", border: "#25303f", borderStrong: "#36465c", text: "#f1f5f9", soft: "#cbd5e1", muted: "#94a3b8", green: "#6ee7b7", blue: "#7dd3fc", red: "#f87171" },
  modern_obsidian:    { mode: "dark",  gold: "#f5b041", bright: "#f8c471", hover: "#26232b", bg: "#0d0d10", shell: "#121216", card: "#18181e", inset: "#0a0a0c", border: "#262630", borderStrong: "#383846", text: "#f4f4f6", soft: "#d4d4dc", muted: "#9696a4", green: "#4ade80", blue: "#60a5fa", red: "#f87171" },
  terragroup_clean:   { mode: "light", gold: "#0284c7", bright: "#0369a1", hover: "#dff0f8", bg: "#f1f5f9", shell: "#e2e8f0", card: "#ffffff", inset: "#f8fafc", border: "#cbd5e1", borderStrong: "#94a3b8", text: "#0f172a", soft: "#1e293b", muted: "#475569", green: "#16a34a", blue: "#0284c7", red: "#dc2626" },
  halloween_cultist:  { mode: "dark",  gold: "#ff8a2b", bright: "#ffaa61", hover: "#2c1b29", bg: "#120c14", shell: "#19111d", card: "#221728", inset: "#0d080f", border: "#35223d", borderStrong: "#4f325c", text: "#faf4f8", soft: "#e2d4e4", muted: "#ab92b0", green: "#84cc16", blue: "#c084fc", red: "#fb7185" },
};

const I18N_UI = {
  es: {
    brand_sub: "TACTICAL TARKOV COMPANION",
    nav_kb: "BASE DE CONOCIMIENTO",
    tab_cc: "Overview",
    nav_prog: "PROGRESIÓN",
    tab_quests: "Quests",
    tab_raid_planner: "Quest Planner",
    tab_kord_breach: "Kord Breach",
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
    cc_hero_sub: "Quests con pines exactos en mapa, Quest Planner, mapa interactivo Kord Breach, Lightkeeper, Skills 0–51, armas, munición y refugio en tu PC.",
    btn_plan_raid: "Abrir Quest Planner →",
    btn_open_kord: "Abrir Kord Breach →",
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
    card_quests_d: "Objetivos con pines marcados en mapa, recompensas y guías de los 11 traders.",
    card_planner_t: "Quest Planner",
    card_planner_d: "Secuencia óptima de raids según tus metas y ruta mínima desde el spawn.",
    card_kord_t: "Kord Breach",
    card_kord_d: "Mapa interactivo de documentos Season 1 (kordmap.wiki) y guía offline.",
    card_lk_t: "Lightkeeper",
    card_lk_d: "Guía completa de acceso a la isla (To the Light 01–09), DSP y recompensas.",
    card_icebreaker_t: "Icebreaker",
    card_icebreaker_d: "Expedición al rompehielos Boreas, tarifas, escalado Solo/Duo/Trio y tarjetas.",
    card_terminal_t: "Terminal",
    card_terminal_d: "Incursión final en el puerto Terminal, 4 finales, Black Division y RUAF.",
    card_story_t: "Main Story",
    card_story_d: "Los 10 capítulos de la campaña principal, investigaciones, finales y galerías.",
    card_kappa_t: "Road to Kappa",
    card_kappa_d: "Misiones obligatorias de Collector y los 44 ítems Found in Raid del alijo Kappa.",
    card_skills_t: "Skills & Mastery",
    card_skills_d: "Simulador interactivo 0–51, efectos por nivel, Perks Élite y Prestige 1–6.",
    card_ach_t: "Achievements",
    card_ach_d: "Requisitos, rareza, emblemas oficiales y seguimiento de los 235 logros.",
    card_items_t: "Items",
    card_items_d: "Ítems FiR, Collector Kappa, Llaves, Medicina y Trueques con miniaturas reales.",
    card_cont_t: "Secure Containers",
    card_cont_d: "Contenedores seguros, rigs, mochilas y comparativa SICC vs Docs.",
    card_weapons_t: "Weapons",
    card_weapons_d: "Las 118 armas con calibre, cadencia RPM, ergonomía y builds meta.",
    card_builder_t: "Weapon Builder",
    card_builder_d: "Workbench interactivo de accesorios por ranura con stats y miniaturas reales.",
    card_ammo_t: "Ammunition",
    card_ammo_d: "Compará daño, penetración, daño de armadura y velocidad de 203 proyectiles.",
    card_armour_t: "Armour",
    card_armour_d: "261 chalecos, placas balísticas Clases 1–6, cascos, visores y auriculares.",
    card_duel_t: "Ammo vs Armour",
    card_duel_d: "Simulador de penetración por clase, STK, TTK y enfrentamiento contra Bosses.",
    card_maps_t: "Maps",
    card_maps_d: "Ubicaciones, extracciones PMC/Scav, zonas de bosses y marcadores propios.",
    card_bosses_t: "Bosses & Enemies",
    card_bosses_d: "Bosses con tasas PvP/PvE, escoltas, vida total y las 6 facciones enemigas.",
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
    nav_kb: "KNOWLEDGE BASE",
    tab_cc: "Overview",
    nav_prog: "PROGRESSION",
    tab_quests: "Quests",
    tab_raid_planner: "Quest Planner",
    tab_kord_breach: "Kord Breach",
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
    cc_hero_sub: "Pinned quest objectives on tactical maps, Quest Planner, Kord Breach interactive document map, Lightkeeper, Skills 0–51, weapons, ammo and hideout.",
    btn_plan_raid: "Open Quest Planner →",
    btn_open_kord: "Open Kord Breach →",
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
    card_quests_d: "Pinned quest map objectives, rewards and full walkthroughs across 11 traders.",
    card_planner_t: "Quest Planner",
    card_planner_d: "Optimal raid sequence from your Trader or Kappa goals and shortest spawn route.",
    card_kord_t: "Kord Breach",
    card_kord_d: "Season 1 interactive documents map (kordmap.wiki) and offline guide.",
    card_lk_t: "Lightkeeper",
    card_lk_d: "Full island unlock guide (To the Light 01–09), DSP transmitter and rewards.",
    card_icebreaker_t: "Icebreaker",
    card_icebreaker_d: "Icebreaker Boreas expedition, fare items, Solo/Duo/Trio scaling and keycards.",
    card_terminal_t: "Terminal",
    card_terminal_d: "Final port Terminal raid, all 4 endings, Black Division and RUAF.",
    card_story_t: "Main Story",
    card_story_d: "All 10 main campaign chapters, investigations, endings and galleries.",
    card_kappa_t: "Road to Kappa",
    card_kappa_d: "Collector required quests and all 44 Found in Raid items.",
    card_skills_t: "Skills & Mastery",
    card_skills_d: "Interactive 0–51 skill simulator, level bonuses, Elite perks and Prestige 1–6.",
    card_ach_t: "Achievements",
    card_ach_d: "Requirements, rarity badges and tracking across 235 achievements.",
    card_items_t: "Items",
    card_items_d: "FiR items, Collector Kappa, Keys, Medical and Barters with real thumbnails.",
    card_cont_t: "Secure Containers",
    card_cont_d: "Secure containers, rigs, backpacks and SICC vs Docs comparison.",
    card_weapons_t: "Weapons",
    card_weapons_d: "All 118 weapons with fire rate, ergonomics and meta builds.",
    card_builder_t: "Weapon Builder",
    card_builder_d: "Interactive attachment workbench with live stats and real thumbnails.",
    card_ammo_t: "Ammunition",
    card_ammo_d: "Compare damage, penetration, armour damage and velocity across 203 rounds.",
    card_armour_t: "Armour",
    card_armour_d: "261 armour vests, ballistic plates Class 1–6, helmets and headsets.",
    card_duel_t: "Ammo vs Armour",
    card_duel_d: "Class penetration ratings, STK/TTK simulator and boss comparisons.",
    card_maps_t: "Maps",
    card_maps_d: "Locations, PMC/Scav extracts, boss zones and interactive custom pins.",
    card_bosses_t: "Bosses & Enemies",
    card_bosses_d: "Bosses with live PvP/PvE spawn rates, guards and 6 enemy factions.",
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
  navHistory: [],
  searchDebounce: null,
};

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}
window.escapeHtml = escapeHtml;

function showToast(msg) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove("show"), 2600);
}
window.showToast = showToast;

function applySkin(skinId) {
  const clean = SKINS_PALETTE[skinId] ? skinId : "tarkov_index_dark";
  state.skinId = clean;
  const raw = state.bootstrap?.skins?.[clean] || {};
  const fb = SKINS_PALETTE[clean];
  const isLight = clean === "tarkov_index_light" || clean === "terragroup_clean";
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
  setVar("--ti-text", raw.text_main || fb.text);
  setVar("--ti-text-soft", raw.text_soft || fb.soft);
  setVar("--ti-text-muted", raw.text_muted || fb.muted);
  setVar("--ti-text-dim", raw.text_dim || raw.text_muted || fb.muted);
  setVar("--ti-green", raw.accent_green || fb.green);
  setVar("--ti-blue", raw.accent_blue || fb.blue);
  setVar("--ti-red", raw.accent_red || fb.red);

  const lbl = document.getElementById("theme-toggle-lbl");
  if (lbl) lbl.textContent = isLight ? "Light" : "Dark";
  const sel = document.getElementById("prof-skin-sel");
  if (sel) sel.value = clean;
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
  if (tabKey === "season_docs") return "Kord Breach";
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

function syncSidebarActiveItem(resolved, subtab) {
  const defaultSub = {
    quests: "quests", weapons: "arsenal", ballistics: "matrix", flea: "fir", pmc_systems: "skills",
  };
  const targetSub = subtab || defaultSub[resolved] || "";
  const items = Array.from(document.querySelectorAll(".nav-item[data-tab]"));
  let matched = false;
  for (const btn of items) {
    const bt = btn.dataset.tab;
    const bs = btn.dataset.subtab || defaultSub[bt] || "";
    const exact = bt === resolved && bs === targetSub;
    if (exact) matched = true;
    btn.classList.toggle("active", exact);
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
  dynSec.innerHTML = `<div style="padding:36px;text-align:center;color:var(--ti-text-muted)">Cargando…</div>`;

  const V = window.TTCViews || {};
  try {
    if (resolved === "raid_planner" && V.renderRaidPlannerView) await V.renderRaidPlannerView(dynSec, subtab || "progression", opts.preloadedRoute || null);
    else if (resolved === "quests") {
      if (subtab === "traders" && V.renderTradersView) await V.renderTradersView(dynSec);
      else if (V.renderQuestsView) await V.renderQuestsView(dynSec);
    } else if (resolved === "lightkeeper" && V.renderLightkeeperView) await V.renderLightkeeperView(dynSec);
    else if (resolved === "icebreaker" && V.renderIcebreakerView) await V.renderIcebreakerView(dynSec);
    else if (resolved === "terminal" && V.renderTerminalView) await V.renderTerminalView(dynSec);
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
  if (open.length) open[open.length - 1].classList.remove("open");
}

function closeModals() {
  document.querySelectorAll(".modal-backdrop").forEach(m => m.classList.remove("open"));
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

function openSpotlight() {
  const modal = document.getElementById("modal-spotlight");
  const input = document.getElementById("spotlight-input");
  if (!modal || !input) return;
  modal.classList.add("open");
  input.value = "";
  input.focus();
  document.getElementById("spotlight-results").innerHTML =
    `<div style="padding:20px;text-align:center;color:var(--ti-text-muted);font-size:13px">Escribí al menos 2 caracteres para buscar en todo el catálogo…</div>`;
}

async function runSpotlightSearch(q) {
  const container = document.getElementById("spotlight-results");
  if (!container) return;
  if (!q || q.trim().length < 2) {
    container.innerHTML = `<div style="padding:20px;text-align:center;color:var(--ti-text-muted);font-size:13px">Escribí al menos 2 caracteres…</div>`;
    return;
  }
  const results = await window.pywebview?.api?.global_search?.(q.trim());
  if (!results || !results.length) {
    container.innerHTML = `<div style="padding:24px;text-align:center;color:var(--ti-text-muted)">Sin resultados para "${escapeHtml(q)}"</div>`;
    return;
  }
  container.innerHTML = results.map(r => `
    <div class="search-row" data-tab="${escapeHtml(r.tab || "command_center")}">
      <span class="search-cat" style="background:${escapeHtml(r.badge_color || "#394237")}">${escapeHtml(r.category || "DB")}</span>
      <div style="flex:1;min-width:0">
        <div style="font-size:13.5px;font-weight:700;color:var(--ti-text)">${escapeHtml(r.title)}</div>
        <div style="font-size:11.5px;color:var(--ti-text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(r.subtitle || "")}</div>
      </div>
    </div>
  `).join("");
  container.querySelectorAll(".search-row").forEach(row => {
    row.addEventListener("click", () => {
      closeModals();
      switchTab(row.dataset.tab || "command_center");
    });
  });
}

(function setupLightbox() {
  let zoom = 1, panX = 0, panY = 0, dragging = false, sx = 0, sy = 0;
  function apply() {
    const canvas = document.getElementById("lightbox-canvas");
    if (canvas) canvas.style.transform = `translate(${panX}px, ${panY}px) scale(${zoom})`;
  }
  window.openImageLightbox = function (src, title = "Mapa", subtitle = "", overlayHtml = "") {
    const modal = document.getElementById("modal-lightbox");
    const img = document.getElementById("lightbox-img");
    const overlay = document.getElementById("lightbox-overlay");
    if (!modal || !img || !src) return;
    img.src = src;
    if (overlay) overlay.innerHTML = overlayHtml || "";
    document.getElementById("lightbox-title").textContent = title;
    document.getElementById("lightbox-sub").textContent = subtitle;
    zoom = 1; panX = 0; panY = 0;
    apply();
    modal.classList.add("open");
  };
  window.addEventListener("DOMContentLoaded", () => {
    const stage = document.getElementById("lightbox-stage");
    document.getElementById("lightbox-zoom-in")?.addEventListener("click", () => { zoom = Math.min(4.5, zoom + 0.3); apply(); });
    document.getElementById("lightbox-zoom-out")?.addEventListener("click", () => { zoom = Math.max(0.5, zoom - 0.3); apply(); });
    document.getElementById("lightbox-zoom-reset")?.addEventListener("click", () => { zoom = 1; panX = 0; panY = 0; apply(); });
    document.getElementById("lightbox-close")?.addEventListener("click", closeTopModal);
    stage?.addEventListener("wheel", (e) => {
      e.preventDefault(); zoom = Math.max(0.5, Math.min(4.5, zoom + (e.deltaY < 0 ? 0.18 : -0.18))); apply();
    }, { passive: false });
    stage?.addEventListener("mousedown", (e) => { dragging = true; sx = e.clientX - panX; sy = e.clientY - panY; stage.style.cursor = "grabbing"; });
    window.addEventListener("mousemove", (e) => { if (!dragging) return; panX = e.clientX - sx; panY = e.clientY - sy; apply(); });
    window.addEventListener("mouseup", () => { if (!dragging) return; dragging = false; if (stage) stage.style.cursor = "grab"; });
  });
})();

/* ================= ARRANQUE & EVENTOS ================= */
async function hydrateApp() {
  if (!window.pywebview?.api?.get_bootstrap) return;
  const boot = await window.pywebview.api.get_bootstrap();
  state.bootstrap = boot;
  state.pmcLevel = Number(boot.pmc_level || 1);
  state.alwaysOnTop = Boolean(boot.always_on_top);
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
}

function bindEvents() {
  document.querySelectorAll(".nav-item[data-tab], .brand-home-btn[data-tab]").forEach(btn => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab, { subtab: btn.dataset.subtab || "" }));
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

  document.getElementById("btn-theme-toggle")?.addEventListener("click", async () => {
    const next = SKINS_PALETTE[state.skinId]?.mode === "light" ? "tarkov_index_dark" : "tarkov_index_light";
    applySkin(next);
    await window.pywebview?.api?.set_skin?.(next);
  });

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
    state.searchDebounce = setTimeout(() => runSpotlightSearch(e.target.value), 160);
  });

  document.querySelectorAll(".modal-backdrop").forEach(bd => {
    bd.addEventListener("click", (e) => { if (e.target === bd) bd.classList.remove("open"); });
  });
  window.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); openSpotlight(); }
    else if (e.key === "Escape") closeTopModal();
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
