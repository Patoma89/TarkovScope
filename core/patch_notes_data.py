"""
TarkovScope - Historial de Notas de Versión (Patch Notes) Bilingüe (ES / EN)
Módulo de datos puro (sin dependencias de UI) para mostrar qué cambia en cada versión.
"""
from typing import Any, Dict, List

PATCH_NOTES: List[Dict[str, Any]] = [
    {
        "version": "3.2.0",
        "tag": "EFT Patch 1.4.0.1 — UNTAR Control",
        "title_es": "Actualización Escape from Tarkov 1.4.0.1: 486 Quests, End of the Line, Season 2 UNTAR Control y Povodyr",
        "title_en": "Escape from Tarkov 1.4.0.1 Update: 486 Quests, End of the Line, Season 2 UNTAR Control & Povodyr",
        "items": [
            {
                "kind": "NEW",
                "es": "Catálogo de misiones ampliado de 459 a 486 quests con las 27 misiones nuevas de Patch 1.4.0.0/1.4.0.1 (cadena completa 'The Guiding Hand' de 8 quests incl. 'Price of Scientific Discovery' → S I C C pouch, 4 quests del búnker NODE-3, 'No One Walks Away from This Business' y las 14 quests de Season 2: UNTAR Control + Winter Drops 2027).",
                "en": "Quest catalog expanded from 459 to 486 quests with all 27 new Patch 1.4.0.0/1.4.0.1 tasks (full 8-quest 'The Guiding Hand' chain incl. 'Price of Scientific Discovery' → S I C C pouch, 4 NODE-3 bunker quests, 'No One Walks Away from This Business', and 14 Season 2: UNTAR Control + Winter Drops 2027 tasks).",
            },
            {
                "kind": "NEW",
                "es": "Nuevo mapa subterráneo End of the Line (NODE-3 bajo Peak Likhapallo, 40 min, Sin Seguro, 2 tránsitos desde Woods) con plano esquemático offline, spawns de Tunnel map, extracciones actualizadas y Hotfix 1.4.0.1 (reglas de hostilidad UNTAR y mayor botín en el búnker).",
                "en": "New underground bunker map End of the Line (NODE-3 beneath Peak Likhapallo, 40 min, No Insurance, 2 Woods transits) with offline schematic map, Tunnel map spawns, updated extracts, and Hotfix 1.4.0.1 (UNTAR hostility rules & boosted bunker loot).",
            },
            {
                "kind": "NEW",
                "es": "Nuevo Boss Povodyr (990 HP, 120 cabeza, 5×3 bolsillos, Benelli M3, 100% spawn, seguidores reales 665 HP + 5 fantasma), nueva facción IA UNTAR Peacekeepers, 3 nuevas armas (GIAT FAMAS G2, HK G3 SEF, HK 417A2) y munición 5.7x28mm SS201 FMJ + rebalanceo SB193.",
                "en": "New Boss Povodyr (990 HP, 120 head, 5×3 pockets, Benelli M3, 100% spawn, 665 HP real + 5 phantom followers), new UNTAR Peacekeepers AI faction, 3 new weapons (GIAT FAMAS G2, HK G3 SEF, HK 417A2), and 5.7x28mm SS201 FMJ round + SB193 rebalance.",
            },
            {
                "kind": "NEW",
                "es": "Battle Pass Tracker nativo en galería visual de 5 columnas con las 103/103 cartas oficiales de BSG descargadas offline (Season 2: UNTAR Control + Season 1: Kord Breach), botones Track / Ignorar / Completar ✓, documentos requeridos editables (+) por tarjeta, cupos diarios por modo y recomendador de mapas.",
                "en": "Native 5-column visual Battle Pass Tracker with all 103/103 official offline BSG reward cards (Season 2: UNTAR Control + Season 1: Kord Breach), Track / Ignore / Complete ✓ actions, editable per-card required documents (+), per-mode daily caps, and best-map recommender.",
            },
            {
                "kind": "IMPROVED",
                "es": "Road to Kappa (Collector) actualizado a los 49 ítems vigentes del parche 1.4.0 (5 nuevos posters de streamers con renders oficiales), 148/154 emblemas hexagonales oficiales de logros y sidebar consolidado en 10 hubs limpios con barra superior dinámica y menú de Patch Notes en el footer.",
                "en": "Road to Kappa (Collector) updated to all 49 active Patch 1.4.0 items (5 new streamer posters with official renders), 148/154 official hexagonal achievement emblems, and sidebar consolidated into 10 clean hubs with dynamic top hub bar and footer Patch Notes button.",
            },
            {
                "kind": "IMPROVED",
                "es": "Selector desplegable de Skins directo en el header con íconos y muestras de color en vivo, curado a 6 temas bien diferenciados (🌙 TTC Dark, ☀️ TTC Light, 🧪 Labs NVG, 🔥 Kord Breach, 🛡️ UNTAR Control y 🎃 Halloween), corrección del checklist del Raid HUD, reordenamiento UX de Lightkeeper y fixes globales de overflow/responsividad.",
                "en": "Header Skin Switcher popover with icons and live color swatches, curated down to 6 distinct themes (🌙 TTC Dark, ☀️ TTC Light, 🧪 Labs NVG, 🔥 Kord Breach, 🛡️ UNTAR Control, and 🎃 Halloween), Raid HUD checklist fix, Lightkeeper UX reorder, and global overflow/responsive layout fixes.",
            },
        ],
    },
    {
        "version": "3.1.0",
        "tag": "Next-Gen Frameless UI",
        "title_es": "Ventana Frameless, Fuentes Offline, Command Palette Pro, Gráfico Balístico y Modo In-Raid HUD",
        "title_en": "Frameless Window, Offline Fonts, Command Palette Pro, Ballistics Chart & In-Raid HUD Mode",
        "items": [
            {
                "kind": "NEW",
                "es": "Shell Frameless estilo Discord/VS Code con barra superior integrada (minimizar, maximizar/restaurar, cerrar y arrastre nativo), tipografía táctica 100% offline (Barlow Condensed, Inter y JetBrains Mono) y Design System 2.0 con elevación y micro-transiciones.",
                "en": "Discord/VS Code-style frameless shell with integrated titlebar (minimize, maximize/restore, close and native drag), 100% offline tactical typography (Barlow Condensed, Inter and JetBrains Mono), and Design System 2.0 with elevation and micro-transitions.",
            },
            {
                "kind": "NEW",
                "es": "Sidebar colapsable a rail de 64 px (Ctrl+B), Command Palette Pro (Ctrl+K) con navegación completa por teclado, recientes y acciones rápidas (>), y Slide-Over Drawer lateral para inspección rápida de Armas, Quests y piezas del Weapon Builder.",
                "en": "Collapsible 64 px icon rail sidebar (Ctrl+B), Command Palette Pro (Ctrl+K) with full keyboard navigation, recents and quick actions (>), and a Slide-Over Drawer for quick inspection of Weapons, Quests and Weapon Builder parts.",
            },
            {
                "kind": "NEW",
                "es": "Gráfico interactivo de dispersión Balística (Daño vs. Penetración con bandas Clase 1–6), preview hover-delta en tiempo real en el Weapon Builder, zoom anclado al cursor en Mapas/Lightbox y nuevo Modo In-Raid HUD compacto (430×780, Ctrl+Shift+R) para segundo monitor.",
                "en": "Interactive Ballistics Scatter Plot (Damage vs. Penetration with Class 1–6 bands), live hover-delta preview in the Weapon Builder, cursor-anchored pan/zoom in Maps/Lightbox, and compact In-Raid HUD Mode (430×780, Ctrl+Shift+R) for second monitors.",
            },
        ],
    },
    {
        "version": "3.0.2",
        "tag": "Weapon Builder Overhaul",
        "title_es": "Weapon Builder Pro: Compatibilidad Estricta, 100% Íconos, Auto-Optimizador Realista y UI 16× Más Rápida",
        "title_en": "Weapon Builder Overhaul: Strict Compatibility, 100% Icons, Realistic Optimizer & 16× Faster UI",
        "items": [
            {
                "kind": "FIX",
                "es": "Compatibilidad estricta por plataforma, calibre y montura dovetail (regex con límites de palabra que elimina falsos positivos entre armas) y 100% de íconos PNG reales asignados a los 1.601 accesorios.",
                "en": "Strict compatibility by platform, caliber, and dovetail mount (word-boundary regex eliminating cross-weapon false positives) with 100% real PNG icons mapped across all 1,601 attachments.",
            },
            {
                "kind": "IMPROVED",
                "es": "Rendimiento UI del Modding Studio Pro (~16× más rápido al abrir y ~10× al cambiar de ranura) mediante widgets nativos tk con caché PhotoImage en RAM, actualización in-place de ranuras, selector de armas acelerado y blueprint responsivo con corrección DPI.",
                "en": "Modding Studio Pro UI performance (~16× faster open and ~10× faster slot switching) via native tk rows with RAM PhotoImage cache, in-place slot bar updates, faster weapon picker, and DPI-aware responsive blueprint.",
            },
            {
                "kind": "IMPROVED",
                "es": "Auto-optimizador realista (sin miras nocturnas dovetail en armas OTAN ni cargadores diminutos en rifles automáticos), caché LRU en el compositor visual, sanitización de imports Base64/JSON y suite ampliada a 190 pruebas unitarias.",
                "en": "Realistic auto-optimizer (no dovetail night-vision optics on NATO rifles or tiny mags on automatic primaries), LRU cache in the visual compositor, Base64/JSON import sanitization, and 190 unit tests.",
            },
        ],
    },
    {
        "version": "3.0.1",
        "tag": "Security, A11y & Resilience Update",
        "title_es": "Cliente HTTP Resiliente, Seguridad del Actualizador, Accesibilidad WCAG y Estabilidad",
        "title_en": "Resilient HTTP Client, Updater Hardening, WCAG Accessibility & Stability",
        "items": [
            {
                "kind": "IMPROVED",
                "es": "Cliente HTTP resiliente compartido (connection pooling y reintentos automáticos ante 429/5xx) adoptado en los 8 módulos de red, junto con optimización de SQLite WAL (caché en RAM de 8 MB y busy_timeout de 15 s).",
                "en": "Shared resilient HTTP client (connection pooling and automatic retries on 429/5xx) across all 8 networking modules, plus SQLite WAL tuning (8 MB RAM cache and 15 s busy_timeout).",
            },
            {
                "kind": "FIX",
                "es": "Descarga atómica vía archivo temporal .part en el actualizador con validación estricta de hosts oficiales de GitHub por HTTPS, Mutex Windows para actualizaciones limpias con Inno Setup y compilación sin UPX para reducir falsos positivos.",
                "en": "Atomic .part download in the updater with strict HTTPS GitHub host validation, Windows Mutex for clean Inno Setup upgrades, and non-UPX packaging to reduce antivirus false positives.",
            },
            {
                "kind": "IMPROVED",
                "es": "Accesibilidad WCAG 2.2 AA en WebView2 (role=\"dialog\", aria-modal, aria-live, aria-label, :focus-visible, prefers-reduced-motion), cierre por capas del visor Lightbox, alt en el 100% de las imágenes y suite ampliada a 177 pruebas unitarias.",
                "en": "WCAG 2.2 AA accessibility in WebView2 (role=\"dialog\", aria-modal, aria-live, aria-label, :focus-visible, prefers-reduced-motion), layered Lightbox dismissal, alt text on 100% of images, and 177 unit tests.",
            },
        ],
    },
    {
        "version": "3.0.0",
        "tag": "Major Release",
        "title_es": "Icebreaker & Terminal Modulares, Bosses PvP/PvE/Seasonal + Día/Noche, Reloj Cultistas, Lightkeeper & Discord",
        "title_en": "Modular Icebreaker & Terminal, Bosses PvP/PvE/Seasonal + Day/Night, Cultist Clock, Lightkeeper & Discord",
        "items": [
            {
                "kind": "NEW",
                "es": "Rediseño modular de Icebreaker (Boreas) y Terminal con 4 submenús sticky, checklists interactivas, 4 finales dedicados con objetivo activo y Master-Detail Stepper (6 fases Boreas / Etapas 01–12 Terminal).",
                "en": "Modular redesign of Icebreaker (Boreas) and Terminal with 4 sticky sub-tabs, interactive checklists, 4 dedicated endings with active target route and Master-Detail Stepper (6 Boreas phases / Terminal Stages 01–12).",
            },
            {
                "kind": "NEW",
                "es": "Bosses & Enemies v3.0 con tasas comparativas PvP / PvE / Seasonal, filtro y variaciones Día/Noche, reloj dual de Tarkov en barra superior y en Bosses con indicador Cultistas ON/OFF y cuenta regresiva, y corrección del spawn único de The Wedge en Deck 3 de Icebreaker.",
                "en": "Bosses & Enemies v3.0 featuring PvP / PvE / Seasonal spawn comparisons, Day/Night variations & filter, live dual Tarkov clock in header and Bosses with Cultists ON/OFF countdown, plus fixed single Deck 3 Icebreaker spawn for The Wedge.",
            },
            {
                "kind": "NEW",
                "es": "Perfiles independientes por modo (PvP / PvE / Seasonal), guía completa de Lightkeeper (To the Light 01–09), Quest Planner, 8 skins oficiales (incluyendo TarkovIndex Dark/Light) e invitación oficial de Discord.",
                "en": "Independent mode profiles (PvP / PvE / Seasonal), complete Lightkeeper guide (To the Light 01–09), Quest Planner, 8 official skins (including TarkovIndex Dark/Light) and official Discord server invite.",
            },
        ],
    },
    {
        "version": "2.1.1",
        "tag": "Live Spawns & Polish Update",
        "title_es": "Spawns Live Automáticos de Bosses, Tasas por Mapa & Base de Datos Limpia",
        "title_en": "Automatic Live Boss Spawns, Per-Map Rates & Clean Database",
        "items": [
            {
                "kind": "NEW",
                "es": "Auto-sincronización LIVE en segundo plano de spawns de Bosses (PvE y PvP vía eftboss.com) al abrir la app o entrar a Bosses, con soporte completo para night-factory y reflejo real de 0% cuando un boss está desactivado (ej. Kollontay).",
                "en": "Background LIVE auto-sync of Boss spawns (PvE & PvP via eftboss.com) at startup and on opening Bosses, including full night-factory support and accurate 0% reporting when a boss is inactive (e.g. Kollontay).",
            },
            {
                "kind": "IMPROVED",
                "es": "Vista de Bosses & Mapas 2D actualizada con tasas exactas por mapa, indicador de estado Live y formateo limpio de escoltas y tácticas.",
                "en": "Updated Bosses & 2D Maps views with per-map spawn chances, Live sync badge, and clean formatting for guards and combat tactics.",
            },
            {
                "kind": "IMPROVED",
                "es": "Limpieza de UTF-8 BOM en requirements.txt, base SQLite inicial sin progreso residual y suite ampliada a 157 pruebas unitarias aisladas.",
                "en": "Removed UTF-8 BOM from requirements.txt, clean initial SQLite database without residual progress, and 157 isolated unit tests.",
            },
        ],
    },
    {
        "version": "2.1.0",
        "tag": "Quality of Life Release",
        "title_es": "Checklist Pre-Raid Persistente, Atajo Global Ctrl+Alt+T & Aislamiento de Tests",
        "title_en": "Persistent Pre-Raid Checklist, Global Hotkey Ctrl+Alt+T & Isolated Test Suite",
        "items": [
            {
                "kind": "NEW",
                "es": "Checklist rápido Pre-Raid en el Centro de Mando (Llaves, Médicos, Comida/Agua, Munición, Granadas, Seguro) con ítems personalizados y reinicio en 1 clic.",
                "en": "Quick Pre-Raid Checklist in the Command Center (Keys, Meds, Food/Water, Ammo, Grenades, Insurance) with custom items and 1-click reset.",
            },
            {
                "kind": "NEW",
                "es": "Atajo global nativo de Windows (Ctrl+Alt+T) para mostrar u ocultar la ventana al instante desde el juego o segundo monitor + botón Siempre Encima (Pin) en el Top HUD.",
                "en": "Native Windows global hotkey (Ctrl+Alt+T) to toggle window visibility instantly from the game or second monitor + Always-on-Top Pin button in the Top HUD.",
            },
            {
                "kind": "IMPROVED",
                "es": "Aislamiento total de pruebas unitarias sobre bases temporales SQLite y limpieza del repositorio.",
                "en": "Full SQLite unit test isolation using temporary databases and repository cleanup.",
            },
        ],
    },
    {
        "version": "2.0.0",
        "tag": "Major Release",
        "title_es": "Interfaz Next-Gen GPU (Edge WebView2), Kord Breach, 1.602 Attachments, 235 Logros & Mapas Calibrados",
        "title_en": "Next-Gen GPU UI (Edge WebView2), Kord Breach, 1,602 Attachments, 235 Achievements & Calibrated Maps",
        "items": [
            {
                "kind": "NEW",
                "es": "Nueva interfaz gráfica Next-Gen acelerada por GPU (Edge WebView2 + Glassmorphism) con 60 FPS fluidos, selector único de 6 skins instantáneas en 1 ms, nivel de PMC editable (1–79), cambio de idioma ES/EN en vivo y Visor Lightbox con Zoom/Pan.",
                "en": "Brand-new GPU-accelerated Next-Gen UI (Edge WebView2 + Glassmorphism) at smooth 60 FPS, single-click 6 skins in 1 ms, editable PMC level (1–79), live ES/EN language switch and Zoom/Pan Image Lightbox.",
            },
            {
                "kind": "NEW",
                "es": "Nueva pestaña Kord Breach (Season 1) con mapa interactivo embebido de kordmap.wiki, caché persistente en disco y cambio instantáneo en 0 ms sin recargar.",
                "en": "New Kord Breach (Season 1) tab with embedded interactive kordmap.wiki maps, persistent disk cache and 0 ms tab switching without reloads.",
            },
            {
                "kind": "NEW",
                "es": "Centro de Mando ampliado con 8 paneles interactivos 100% clickeables (Quests, Collector Kappa, Hideout, Logros, Radar de Bosses, Refugio Disponible, Llaves de Quest, Historia & Gunsmith).",
                "en": "Expanded Command Center with 8 fully clickable live panels (Quests, Kappa Collector, Hideout, Achievements, Boss Radar, Ready Hideout Upgrades, Quest Keys, Story & Gunsmith).",
            },
            {
                "kind": "IMPROVED",
                "es": "Modding Studio Pro expandido con 1.602 attachments oficiales de la Wiki, buscador rápido de piezas y las 110 miniaturas reales de armas.",
                "en": "Modding Studio Pro expanded to 1,602 official Wiki attachments, quick part search and all 110 real weapon thumbnails.",
            },
            {
                "kind": "IMPROVED",
                "es": "Mapas 2D calibrados con capas oficiales de tarkov.dev (Extracciones PMC/Scav, Puertas con Llave, Spawns de Bosses auditados visualmente contra la Wiki y Pines personales), Balística 0–6 alineada a eft-ammo.com, 235 Logros oficiales, Ítems FiR modernizados y Lore independiente.",
                "en": "Calibrated 2D Maps with official tarkov.dev layers (PMC/Scav extracts, Locked Doors, Wiki-verified Boss spawns & personal pins), eft-ammo.com 0–6 Ballistics matrix, 235 official Achievements, redesigned FiR checklist and standalone Lore section.",
            },
        ],
    },
    {
        "version": "1.5.1",
        "tag": "Release",
        "title_es": "Pre-calentamiento RAM de Miniaturas, Cambio de Pestañas 0 ms & Thumbs Empaquetados",
        "title_en": "RAM Thumbnail Pre-Warm, 0 ms Tab Switching & Bundled Pre-Scaled Thumbs",
        "items": [
            {
                "kind": "IMPROVED",
                "es": "450 miniaturas pre-escaladas incluidas en cache/thumbs/ dentro del repositorio e instalador para carga en 0 ms tras instalar o actualizar.",
                "en": "450 pre-scaled thumbnails bundled in cache/thumbs/ across the repository and installer for 0 ms loading right after installing or updating.",
            },
            {
                "kind": "IMPROVED",
                "es": "Pre-calentamiento asíncrono en RAM (prewarm_ui_thumbnails) al iniciar la app para más de 1.600 íconos (Armas, Llaves, Medicina, Provisiones, Contenedores, Blindajes, Barters, Hideout, Skills y Traders).",
                "en": "Asynchronous background RAM pre-warming (prewarm_ui_thumbnails) at startup for 1,600+ icons (Weapons, Keys, Medical, Provisions, Containers, Armor, Barters, Hideout, Skills & Traders).",
            },
            {
                "kind": "IMPROVED",
                "es": "Caché en memoria RAM para preferencias de usuario y estado de KPIs del Top HUD, eliminando lecturas SQLite al cambiar entre pestañas.",
                "en": "In-memory RAM caching for user preferences and Top HUD KPI state, eliminating SQLite reads on every tab switch.",
            },
        ],
    },
    {
        "version": "1.5.0",
        "tag": "Release",
        "title_es": "Centro de Mando, HUD Táctico, Prestigio 1-6, 45 Provisiones, Facciones IA & UI Moderna",
        "title_en": "Command Center, Tactical HUD, Prestige 1-6, 45 Provisions, AI Factions & Modern UI",
        "items": [
            {
                "kind": "NEW",
                "es": "Centro de Mando (Bento Grid) + Top HUD Bar global con KPIs en vivo y Reloj Dual In-Raid de Tarkov (ciclo 7x) con alerta nocturna de Cultists (22:00-07:00).",
                "en": "Command Center (Bento Grid) + global Top HUD Bar with live KPIs and official Dual In-Raid Tarkov Clock (7x cycle) with Cultists night window alert (22:00-07:00).",
            },
            {
                "kind": "NEW",
                "es": "Sidebar agrupado con indicador activo iluminado (Active Pill), modo colapsable, tipografía híbrida Bender/Segoe UI y 2 skins nuevas: Modern Obsidian y TerraGroup Clean.",
                "en": "Grouped collapsible sidebar with glowing Active Pill, hybrid Bender/Segoe UI typography and 2 new skins: Modern Obsidian and TerraGroup Clean.",
            },
            {
                "kind": "NEW",
                "es": "Prestige 1 a 6 oficial de Wiki (PvE/PvP) con iconos, guía Arena/Ref, 32 Achievements con checklist persistente y catálogo visual de 24 prendas tácticas USEC/BEAR.",
                "en": "Official Wiki Prestige 1-6 (PvE/PvP) with icons, Arena/Ref sync guide, 32 trackable Achievements and visual catalog of 24 USEC/BEAR tactical clothing items.",
            },
            {
                "kind": "NEW",
                "es": "Catálogo completo de 45 Provisiones (comida y bebida) con miniaturas PNG, matriz de 14 efectos de salud/debuffs, 6 Facciones IA activas y guía de Averías de Armas (Malfunctions & regla del 93%).",
                "en": "Complete catalog of 45 official Provisions (food & drink) with PNG thumbnails, 14 Health effects matrix, 6 active AI Factions and Weapon Malfunctions / 93% durability guide.",
            },
            {
                "kind": "IMPROVED",
                "es": "Balística sincronizada al 100% con eft-ammo.com (203 proyectiles, SNB Tier 6, M80A1, Ball 11, Tungsten Carbide AP), los 44 ítems vigentes de Collector (Kappa) y miniaturas en Hideout & Barters.",
                "en": "Ballistics synced 100% with eft-ammo.com (203 rounds, SNB Tier 6, M80A1, Ball 11, Tungsten Carbide AP), all 44 active Collector (Kappa) items and Hideout/Barters thumbnails.",
            },
        ],
    },
    {
        "version": "1.4.0",
        "tag": "Release",
        "title_es": "Quest Tracker, Planner, Idioma ES/EN, Modding Studio Pro & Skills",
        "title_en": "Quest Tracker, Planner, ES/EN Language, Modding Studio Pro & Skills",
        "items": [
            {
                "kind": "NEW",
                "es": "Quest Tracker & Rutas Óptimas por mapa: marcá tus quests activas y calculá el orden más corto desde tu spawn hasta la extracción.",
                "en": "Quest Tracker & Optimal Map Routes: check active quests and compute the shortest route from your spawn to extraction.",
            },
            {
                "kind": "NEW",
                "es": "Planner de Progresión: elegí metas (Kappa, Lightkeeper, niveles de Traders o quests puntuales) y armá un plan unificado de raids.",
                "en": "Progression Planner: pick goals (Kappa, Lightkeeper, Trader levels or specific quests) and generate a unified raid plan.",
            },
            {
                "kind": "NEW",
                "es": "Selector Global de Idioma (Español / English) en la barra lateral con reconstrucción instantánea de la interfaz.",
                "en": "Global Language Switcher (Español / English) in the sidebar with instant UI rebuild.",
            },
            {
                "kind": "NEW",
                "es": "Visor clásico de Patch Notes y badges 'NEW' inteligentes que desaparecen automáticamente al visitar cada novedad.",
                "en": "Classic Patch Notes viewer and smart 'NEW' badges that automatically dismiss once you visit each new feature.",
            },
            {
                "kind": "IMPROVED",
                "es": "Modding Studio PRO: 110/110 imágenes reales de armas, compatibilidad estricta por plataforma, comparación Δ de stats y auto-optimizadores.",
                "en": "Modding Studio PRO: 110/110 real weapon PNGs, strict platform compatibility, Δ stat comparison and auto-optimizers.",
            },
            {
                "kind": "IMPROVED",
                "es": "Pestaña Skills renovada: las 35 skills activas de EFT Wiki con iconos oficiales en grilla y dossier completo Elite Nv. 51.",
                "en": "Revamped Skills tab: all 35 active EFT Wiki skills with official icon grid and full Elite Lv. 51 dossier.",
            },
            {
                "kind": "FIX",
                "es": "Corregido el sistema de Skins en Story & Lore y Quests de la Historia (tarkov_classic, labs_nvg y tactical_slate).",
                "en": "Fixed Skin theming in Story & Lore and Story Quests (tarkov_classic, labs_nvg and tactical_slate).",
            },
        ],
    },
    {
        "version": "1.3.1",
        "tag": "Release",
        "title_es": "Mapas Completos, Bosses PvE & Estabilidad de Instalador",
        "title_en": "Complete Maps, PvE Bosses & Installer Stability",
        "items": [
            {
                "kind": "IMPROVED",
                "es": "Bundling completo de mapas y avatares offline, retratos de Bosses sobre mapas y probabilidades PvE actualizadas.",
                "en": "Full offline bundling of maps and avatars, Boss portraits on maps and updated PvE spawn chances.",
            },
            {
                "kind": "FIX",
                "es": "Aislamiento automático de DB/caché escribible en LocalAppData cuando TTC se instala en Program Files.",
                "en": "Automatic writable DB/cache isolation in LocalAppData when TTC is installed under Program Files.",
            },
            {
                "kind": "FIX",
                "es": "Saneado de variables de entorno PyInstaller al lanzar auto-actualizaciones y mejoras en el instalador de Windows.",
                "en": "Sanitized PyInstaller environment variables during self-update and Windows installer destination guards.",
            },
        ],
    },
    {
        "version": "1.3.0",
        "tag": "Release",
        "title_es": "Blindaje, Contenedores, Barters, PMC Systems & Ctrl+K",
        "title_en": "Armor, Containers, Barters, PMC Systems & Ctrl+K",
        "items": [
            {
                "kind": "NEW",
                "es": "Búsqueda Global Táctica (Ctrl+K) en tiempo real sobre quests, bosses, mapas, munición, llaves, stims y barters.",
                "en": "Global Tactical Search (Ctrl+K) across quests, bosses, maps, ammo, keys, stims and barters.",
            },
            {
                "kind": "NEW",
                "es": "Pestañas dedicadas de Blindaje/Placas (simulación dual Plate + Aramid), Rigs/Mochilas/Cajas, Barters/Cultist Circle y PMC/Karma/BTR/Transits.",
                "en": "Dedicated tabs for Armor/Plates (dual Plate + Aramid simulation), Rigs/Backpacks/Cases, Barters/Cultist Circle and PMC/Karma/BTR/Transits.",
            },
        ],
    },
    {
        "version": "1.2.0",
        "tag": "Release",
        "title_es": "Llaves & Intel, Medicina & Stims, Story & Lore",
        "title_en": "Keys & Intel, Medical & Stims, Story & Lore",
        "items": [
            {
                "kind": "NEW",
                "es": "Catálogo táctico de 230+ Llaves, Keycards y Marked Rooms con checklist personal de llavero.",
                "en": "Tactical catalog of 230+ Keys, Keycards and Marked Rooms with personal keyring checklist.",
            },
            {
                "kind": "NEW",
                "es": "Guía de Medicina, Botiquines & Estimulantes (Stims) con filtro por lesión/síntoma.",
                "en": "Medical, Medkits & Stims guide with symptom/injury filtering.",
            },
            {
                "kind": "NEW",
                "es": "Archivo completo de Historia & Lore (10 capítulos y 72 misiones principales).",
                "en": "Complete Story & Lore archive (10 chapters and 72 main story missions).",
            },
        ],
    },
    {
        "version": "1.1.0",
        "tag": "Release",
        "title_es": "Caché Zero-Lag, Respaldo de Perfil & Skins Tácticas",
        "title_en": "Zero-Lag Cache, Profile Backup & Tactical Skins",
        "items": [
            {
                "kind": "NEW",
                "es": "DataStore en memoria RAM (<1 ms), Exportar/Importar progreso en JSON y selector de Skins tácticas.",
                "en": "In-memory RAM DataStore (<1 ms), JSON profile Export/Import and Tactical Skins switcher.",
            },
            {
                "kind": "IMPROVED",
                "es": "Modo Always-on-Top para usar TTC como compañero rápido sobre el juego.",
                "en": "Always-on-Top window mode for quick companion usage over the game.",
            },
        ],
    },
    {
        "version": "1.0.0",
        "tag": "Release",
        "title_es": "Lanzamiento Inicial de TarkovScope (TTC)",
        "title_en": "Initial Release of TarkovScope (TTC)",
        "items": [
            {
                "kind": "NEW",
                "es": "Bosses & Spawns, Mapas Interactivos con extracciones/POIs, Quests & Traders, Balística & Matriz de Penetración, Arsenal & Gunsmith y Hideout FiR.",
                "en": "Bosses & Spawns, Interactive Maps with extracts/POIs, Quests & Traders, Ballistics & Penetration Matrix, Arsenal & Gunsmith and Hideout FiR.",
            },
        ],
    },
]


def get_patch_notes(lang: str = "es") -> List[Dict[str, Any]]:
    """Devuelve el historial de patch notes adaptado al idioma ('es' o 'en')."""
    is_en = (lang or "es").strip().lower() == "en"
    out: List[Dict[str, Any]] = []
    for rel in PATCH_NOTES:
        out.append(
            {
                "version": rel["version"],
                "tag": rel["tag"],
                "title": rel["title_en"] if is_en else rel["title_es"],
                "items": [
                    {
                        "kind": item["kind"],
                        "text": item["en"] if is_en else item["es"],
                    }
                    for item in rel["items"]
                ],
            }
        )
    return out
