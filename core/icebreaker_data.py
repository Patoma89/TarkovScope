"""
TTC - Datos Puros de la Expedición 'Icebreaker' (Boreas)
Replica 1:1 la estructura, tablas, jefes y galería de TarkovIndex para #icebreaker sin dependencias UI.
"""
from typing import Any, Dict, List

ICEBREAKER_META: Dict[str, Any] = {
    "eyebrow": "EXPEDITION INTELLIGENCE",
    "title": "Icebreaker",
    "subtitle_en": (
        "Investigate the stranded Boreas, a nuclear-powered Paradigm Shipping vessel. "
        "A challenging AI-focused expedition for small squads across game modes."
    ),
    "subtitle_es": (
        "Investigá el buque rompehielos nuclear Boreas de Paradigm Shipping. "
        "Una expedición de alto desafío pensada para grupos pequeños de 1 a 3 jugadores."
    ),
    "banner_url": "/cache/story_chapters/boreas_banner.png",
    "map_thumb_url": "/cache/maps/thumbs/icebreaker.webp",
    "map_full_url": "/cache/maps/icebreaker.png",
    "hero_stats": [
        {
            "label_en": "Raid timer",
            "label_es": "Tiempo de raid",
            "value_en": "50 minutes",
            "value_es": "50 minutos",
        },
        {
            "label_en": "Squad size",
            "label_es": "Escuadra",
            "value_en": "1–3 players",
            "value_es": "1–3 jugadores",
        },
        {
            "label_en": "Entry fee",
            "label_es": "Costo de entrada",
            "value_en": "1 repair kit",
            "value_es": "1 kit de reparación",
        },
    ],
}

ICEBREAKER_ACHIEVEMENT_IDS: List[str] = [
    "ach_wiki_cracks_in_the_ice",
    "ach_wiki_part_of_the_ship_part_of_the_crew",
]

ICEBREAKER_ACCESS_STEPS: List[Dict[str, Any]] = [
    {
        "num": "STEP 01",
        "title_en": "Start Boreas",
        "title_es": "Iniciar Boreas",
        "detail_en": (
            "Begin the Boreas story line with Mechanic (Woods cellular relay and Paradigm Shipping warehouse on Lighthouse) "
            "to unlock the vessel expedition."
        ),
        "detail_es": (
            "Iniciá la historia de Boreas con Mechanic (antena celular en Woods y depósito Paradigm en Lighthouse) "
            "para desbloquear el acceso al buque."
        ),
        "tag": "Woods · Lighthouse",
        "gallery": [
            {"file": "ThirstyDeliveryWoodsMap_28c08bb6.jpg", "caption": "Woods Cellular Tower Location"},
            {"file": "Boreas_Lighthouse_Warehouse_Map_65a17179.jpg", "caption": "Lighthouse Paradigm Warehouse"},
            {"file": "Boreas_Paradigm_Shipping_Directive_d57457ba.jpg", "caption": "Paradigm Shipping Directive"},
        ],
    },
    {
        "num": "STEP 02",
        "title_en": "Get your first kits",
        "title_es": "Conseguir tus primeros kits",
        "detail_en": (
            "Complete Ragman's 'Pay the Fare!' quest (Found-in-Raid wrench & drill tools) and operational tasks "
            "to earn Sudak-Tudak marine repair kits."
        ),
        "detail_es": (
            "Completá la misión de Ragman 'Pay the Fare!' (herramientas FiR) y tareas operacionales "
            "para recibir kits de reparación Sudak-Tudak."
        ),
        "tag": "Ragman · Initial Quest",
        "gallery": [
            {"file": "Boreas_Skiers_Docs_Map_74740869.jpg", "caption": "Smuggler Docs Route"},
            {"file": "Boreas_Equipment_d3869068.jpg", "caption": "Boreas Signal Equipment"},
        ],
    },
    {
        "num": "STEP 03",
        "title_en": "Board the hovercraft",
        "title_es": "Abordar el hovercraft",
        "detail_en": (
            "Use 1 Sudak-Tudak marine repair kit per run to board the smuggler hovercraft from Shoreline OR Lighthouse harbor."
        ),
        "detail_es": (
            "Usá 1 kit Sudak-Tudak por incursión para abordar el hovercraft desde la costa de Shoreline O Lighthouse."
        ),
        "tag": "Shoreline / Lighthouse",
        "gallery": [
            {"file": "ShorelineTransitToIcebreakerMap_80c6d202.jpg", "caption": "Shoreline Hovercraft Map"},
            {"file": "ShorelineTransitToIcebreaker_e107e19e.jpg", "caption": "Shoreline Hovercraft Transit"},
            {"file": "LighthouseTransitToIcebreakerMap_cfb33625.jpg", "caption": "Lighthouse Hovercraft Map"},
            {"file": "LighthouseTransitToIcebreaker_30b1e0c5.jpg", "caption": "Lighthouse Hovercraft Transit"},
        ],
    },
]

ICEBREAKER_ENTRY_ITEM: Dict[str, Any] = {
    "kicker_en": "ENTRY ITEM · ONE USE",
    "kicker_es": "ÍTEM DE ACCESO · UN USO",
    "name": "Sudak-Tudak marine repair kit",
    "icon_url": "/cache/gear/rew_toolset.png",
    "desc_en": (
        "Consumed on transit to board the hovercraft to Boreas. Keep spare kits in your Hideout stash — PvE rewards 10× initial kits (PvP 5×)."
    ),
    "desc_es": (
        "Se consume un kit al abordar el hovercraft hacia Boreas. La misión inicial otorga 10× en PvE y 5× en PvP."
    ),
}

ICEBREAKER_FARE_ITEMS: List[Dict[str, Any]] = [
    {
        "name": "Pipe grip wrench",
        "qty": "×1 · Found in raid",
        "icon_url": "/cache/gear/kappa_inseq_gas_pipe_wrench.png",
        "note_en": "Technical supply crates & toolboxes",
        "note_es": "En cajas técnicas y cajas de herramientas",
    },
    {
        "name": "Ratchet wrench",
        "qty": "×1 · Found in raid",
        "icon_url": "/cache/gear/rew_mpl_50_entrenching_tool.png",
        "note_en": "Industrial shelves & garage spawns",
        "note_es": "Estantes industriales y talleres",
    },
    {
        "name": "Electric drill",
        "qty": "×1 · Found in raid",
        "icon_url": "/cache/gear/rew_gas_analyzer.png",
        "note_en": "Tech stores (Interchange, Reserve & Lighthouse)",
        "note_es": "Tiendas técnicas (Interchange, Reserve, Lighthouse)",
    },
]

ICEBREAKER_BOARDING_CHECKLIST: List[Dict[str, Any]] = [
    {
        "name": "Sudak-Tudak marine repair kit",
        "qty_pve": "×1",
        "qty_pvp": "×1",
        "icon_url": "/cache/gear/rew_toolset.png",
        "note_en": "Consumed at the Shoreline/Lighthouse hovercraft transit point.",
        "note_es": "Se consume en el punto de tránsito del hovercraft.",
    },
    {
        "name": "RSP-30 reactive signal cartridge (Green)",
        "qty_pve": "×1",
        "qty_pvp": "×1",
        "icon_url": "/cache/gear/rew_26x75mm_flare_cartridge_green.png",
        "note_en": "Required flare to call helicopter extraction from the stern helipad.",
        "note_es": "Bengala verde obligatoria para pedir el helicóptero de extracción.",
    },
    {
        "name": "Euros",
        "qty_pve": "×3000",
        "qty_pvp": "×3000",
        "icon_url": "/cache/items/569668774bdc2da2298b4568.webp",
        "note_en": "Fare is €2,400–€2,500 per player. Always bring €3,000 each.",
        "note_es": "Tarifa €2,400–€2,500 por jugador. Llevá siempre €3,000 cada uno.",
    },
    {
        "name": "SZ-1 explosive charge",
        "qty_pve": "×1 (Prapor LL1)",
        "qty_pvp": "×1 (Prapor LL1)",
        "icon_url": "/cache/story_chapters/gallery/Stick_To_It_Activation_Chained_Door_a6051860.jpg",
        "note_en": "Bought from Prapor LL1; used to breach the chained door above the engine room.",
        "note_es": "Se compra en Prapor LL1 para volar la puerta encadenada sobre Sala de Máquinas.",
    },
]

ICEBREAKER_PARTY_SCALING: List[Dict[str, str]] = [
    {
        "metric_en": "Starting Rogues & Knight",
        "metric_es": "Rogues iniciales y Knight",
        "tag": "Opening deck",
        "solo": "Variable",
        "duo": "Variable",
        "trio": "Variable",
    },
    {
        "metric_en": "Engine room",
        "metric_es": "Sala de máquinas",
        "tag": "Lower hold",
        "solo": "4",
        "duo": "6",
        "trio": "8",
    },
    {
        "metric_en": "Helipad",
        "metric_es": "Helipuerto",
        "tag": "Stern deck",
        "solo": "3",
        "duo": "4",
        "trio": "5",
    },
    {
        "metric_en": "Below helipad",
        "metric_es": "Bajo el helipuerto",
        "tag": "Level -2 stairs",
        "solo": "6",
        "duo": "8",
        "trio": "10",
    },
    {
        "metric_en": "Chained door",
        "metric_es": "Puerta encadenada",
        "tag": "SZ-1 breach",
        "solo": "3",
        "duo": "3",
        "trio": "3",
    },
    {
        "metric_en": "The Wedge + Guards",
        "metric_es": "The Wedge y escoltas",
        "tag": "Boss squad",
        "solo": "4",
        "duo": "5",
        "trio": "7",
    },
    {
        "metric_en": "Final staircase / upper deck",
        "metric_es": "Escalera final / cubierta alta",
        "tag": "Bridge / C-1",
        "solo": "5",
        "duo": "5",
        "trio": "5",
    },
]

ICEBREAKER_BOSSES_EXTRACT: Dict[str, Any] = {
    "boss_cards": [
        {
            "name": "The Wedge",
            "badge": "Icebreaker Boss",
            "detail_en": "Spawns exclusively on Icebreaker Boreas alongside armored guards (4 Solo / 5 Duo / 7 Trio).",
            "detail_es": "Jefe exclusivo de Icebreaker Boreas acompañado por su escuadra blindada (4 Solo / 5 Duo / 7 Trio).",
            "avatar_url": "/cache/avatars/wedge.png",
        },
        {
            "name": "Knight",
            "badge": "Goons Leader",
            "detail_en": "Can patrol the opening deck & upper approach alongside Rogue units.",
            "detail_es": "Patrulla la cubierta de entrada junto a grupos de Rogues.",
            "avatar_url": "/cache/avatars/the_goons.png",
        },
        {
            "name": "Black Division & Rogues",
            "badge": "Factions",
            "detail_en": "Heavy Class 5 squads firing high-penetration rounds across tight metallic corridors.",
            "detail_es": "Escuadras pesadas con placas Nivel 5 y munición AP en pasillos estrechos.",
            "avatar_url": "/cache/story_chapters/gallery/BoreasEngineRoom_644a07ab.jpg",
        },
    ],
    "heli_fare_en": "Fare: €2,400–€2,500 per player — Always bring €3,000 each.",
    "heli_fare_es": "Tarifa: €2,400–€2,500 por jugador — Llevá siempre €3,000 cada uno.",
    "no_insurance_en": "No insurance on Icebreaker: insured items lost onboard are NEVER returned.",
    "no_insurance_es": "Sin seguro en Icebreaker: cualquier equipamiento perdido en el buque NO regresa.",
    "zones": [
        {
            "title_en": "Engine Room & Flooded Hold",
            "title_es": "Sala de Máquinas",
            "detail_en": "Dense Rogue/Black Division wave (4/6/8) guarding keycard doors.",
            "detail_es": "Oleada densa (4/6/8) custodiando las puertas de Sala de Máquinas.",
            "image_url": "/cache/story_chapters/gallery/BoreasEngineRoom_644a07ab.jpg",
        },
        {
            "title_en": "Stern Helipad Extraction",
            "title_es": "Extracción en Helipuerto",
            "detail_en": "Pop Green RSP-30 flare + pay €3,000 each on helipad.",
            "detail_es": "Tirá bengala verde RSP-30 y pagá hasta €3,000 en el helipuerto.",
            "image_url": "/cache/story_chapters/gallery/BoreasHelipadToMinusTwoLevel_695f247f.jpg",
        },
        {
            "title_en": "Upper Decks & Bridge",
            "title_es": "Cubiertas Altas y Puente",
            "detail_en": "Code-locked door & Compartment C-1 above.",
            "detail_es": "Puerta con código y acceso a Compartimento C-1.",
            "image_url": "/cache/story_chapters/gallery/BoreasBridgeDoors_7cfcbfba.jpg",
        },
    ],
}

ICEBREAKER_KEYCARDS: List[Dict[str, Any]] = [
    {
        "name": "Boreas crew quarters keycard",
        "icon_url": "/cache/keys/icebreaker_boreas_crew_quarters_keycard.png",
        "unlocks_en": "Unlocks Crew Cabin 18 inside the superstructure.",
        "unlocks_es": "Desbloquea el camarote de tripulación 18 en la superestructura.",
        "spawn_note_en": "Used during superstructure access steps.",
        "spawn_note_es": "Se utiliza en el sector de camarotes de cubierta media.",
        "images": [
            "/cache/story_chapters/gallery/Boreas_crew_quarters_keycard_door_18_map_ac8c2c55.jpg",
            "/cache/story_chapters/gallery/Boreas_crew_quarters_keycard_door_18_41d0da0f.jpg",
        ],
    },
    {
        "name": "Boreas engine room keycard",
        "icon_url": "/cache/keys/icebreaker_boreas_engine_room_keycard.png",
        "unlocks_en": "Opens the Engine Room access door.",
        "unlocks_es": "Abre la puerta sellada hacia Sala de Máquinas.",
        "spawn_note_en": "Spawns on the dead engineer head or hands (3 spots).",
        "spawn_note_es": "Aparece en la cabeza o manos del ingeniero abatido (3 puntos).",
        "images": [
            "/cache/story_chapters/gallery/BoreasEngineRoomKeycardDoorMap_a634f9bd.jpg",
            "/cache/story_chapters/gallery/BoreasEngineRoomKeycardDoor_f0b87614.jpg",
        ],
    },
    {
        "name": "Compartment C-1 keycard",
        "icon_url": "/cache/keys/icebreaker_compartment_c1_keycard.png",
        "unlocks_en": "Opens Compartment C-1 (Captain body & 3 HDDs).",
        "unlocks_es": "Abre Compartimento C-1 (Cuerpo del Capitán y 3 discos HDD).",
        "spawn_note_en": "Found in the left hand of a body on level 9 of Icebreaker.",
        "spawn_note_es": "En la mano izquierda de un cuerpo en el nivel 9 del Icebreaker.",
        "images": [
            "/cache/story_chapters/gallery/Compartment_C-1_keycard_map_d0caac67.jpg",
            "/cache/story_chapters/gallery/Compartment_C-1_keycard_door_84919e42.jpg",
            "/cache/story_chapters/gallery/Compartment_C-1_keycard_spawn_ba0b0d75.jpg",
        ],
    },
    {
        "name": "Compartment C-3 keycard",
        "icon_url": "/cache/keys/icebreaker_compartment_c3_keycard.png",
        "unlocks_en": "Opens Compartment C-3 sealed deck door.",
        "unlocks_es": "Abre la puerta del Compartimento C-3.",
        "spawn_note_en": "High-value industrial and Boreas compartment loot.",
        "spawn_note_es": "Botín técnico y de misión en Compartimento C-3.",
        "images": [
            "/cache/story_chapters/gallery/Compartment_C-3_keycard_map_4f9ef2eb.jpg",
            "/cache/story_chapters/gallery/Compartment_C-3_keycard_door_33c5fc6c.jpg",
        ],
    },
    {
        "name": "BBQ-S43 gas torch",
        "icon_url": "/cache/gear/rew_gas_analyzer.png",
        "unlocks_en": "Thaws the frozen hatch on the roof of the bridge.",
        "unlocks_es": "Descongela la escotilla sellada en el techo del puente.",
        "spawn_note_en": "3 galley/countertop crate spawns before climbing to bridge roof.",
        "spawn_note_es": "3 spawns en cocina/carritos antes de subir al puente.",
        "images": [
            "/cache/story_chapters/gallery/Gas_torch_apply_Icebreaker_bb12bd25.jpg",
            "/cache/story_chapters/gallery/BoreasBBQSpawn1_2f93b207.jpg",
            "/cache/story_chapters/gallery/BoreasBBQSpawn2_63a8f57e.jpg",
        ],
    },
]

ICEBREAKER_ENGINE_KEYCARD_SPAWNS: List[Dict[str, str]] = [
    {
        "url": "/cache/story_chapters/gallery/BoreasEngineRoomKeycardSpawn1_7558467f.jpg",
        "caption_en": "Next to the engineer head",
        "caption_es": "Junto a la cabeza del ingeniero",
    },
    {
        "url": "/cache/story_chapters/gallery/BoreasEngineRoomKeycardSpawn2_f6f17e23.jpg",
        "caption_en": "In the right hand of the engineer",
        "caption_es": "En la mano derecha del ingeniero",
    },
    {
        "url": "/cache/story_chapters/gallery/BoreasEngineRoomKeycardSpawn3_f30f3d35.jpg",
        "caption_en": "In the left hand of the engineer",
        "caption_es": "En la mano izquierda del ingeniero",
    },
]

ICEBREAKER_AUDIO_TAPE: Dict[str, Any] = {
    "title": "Boreas scientist audio tape",
    "items": [
        {
            "name": "Boreas scientist audio tape",
            "icon_url": "/cache/gear/rew_far_forward_gps_signal_amplifier_unit.png",
            "note_en": "Found inside the surviving scientist quarters / desk.",
            "note_es": "En el escritorio/camarote del científico sobreviviente.",
        },
        {
            "name": "Audio recorder",
            "icon_url": "/cache/gear/rew_audio_recorder.png",
            "note_en": "Carry in your special slot to play the tape mid-raid.",
            "note_es": "Equipalo en ranura especial para reproducir la cinta en incursión.",
        },
    ],
    "warning_en": "Bring an Audio recorder and listen during the raid to trigger the next Boreas evidence stage.",
    "warning_es": "Llevá un Audio recorder y reproducí la cinta durante la incursión para avanzar la evidencia de Boreas.",
    "spawn_img": "/cache/story_chapters/gallery/Boreas_scientist_audio_tape_spawn_0419a05b.jpg",
    "intercom_img": "/cache/story_chapters/gallery/BoreasScientistIntercomMap_8b88261a.jpg",
}
