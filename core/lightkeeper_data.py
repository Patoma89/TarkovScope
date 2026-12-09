"""
TarkovScope - Datos Puros del Comerciante Lightkeeper & Cadena 'To the Light'
Replica la estructura editorial de TarkovIndex para Lightkeeper (PvE / PvP / Seasonal).
Módulo 100% puro sin dependencias de UI.
"""
from typing import Any, Dict, List

LIGHTKEEPER_META: Dict[str, Any] = {
    "title": "Lightkeeper",
    "location": "Lighthouse",
    "trader_requirements": "Loyalty level 3",
    "island_access": "Encoded DSP transmitter",
    "avatar_url": "/cache/avatars/lightkeeper.png",
    "subtitle_en": (
        "Unlock Tarkov's in-raid trader, gain access to the Lighthouse peninsula "
        "and explore the quests and exclusive rewards available after meeting him."
    ),
    "subtitle_es": (
        "Desbloqueá al comerciante en incursión de Tarkov, accedé a la península "
        "de Lighthouse y explorá las misiones y recompensas exclusivas tras conocerlo."
    ),
}

TO_THE_LIGHT_QUESTS: List[Dict[str, Any]] = [
    {
        "id": "ttl_01",
        "step": "01",
        "title": "Trust but Verify",
        "trader": "Mechanic",
        "location_label": "The Lab",
        "objectives_en": [
            "Stash the Hard drive with false data in the server room (O11) near the weapon testing area in The Lab (in one raid).",
            "Survive and extract from The Lab through the Ventilation Shaft extraction (requires NO backpack).",
        ],
        "objectives_es": [
            "Esconder el disco duro con datos falsos en la sala de servidores (O11) junto al área de pruebas de armas en The Lab (en una raid).",
            "Sobrevivir y extraer de The Lab por Ventilation Shaft (requiere ir SIN mochila).",
        ],
        "items_required": ["Hard drive with false data", "No backpack (Ventilation Shaft)"],
        "walkthrough_en": "Enter The Lab without a backpack, head to level 1 server room (O11) beside the weapon testing area, plant the Hard drive with false data (40s plant, not lost on death), then extract via Ventilation Shaft in the same raid.",
        "walkthrough_es": "Entrá a The Lab sin mochila, bajá al primer nivel junto al área de pruebas de armas (sala de servidores O11), colocá el disco duro con datos falsos y extraé por Ventilation Shaft en la misma incursión.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_Trust_but_Verify",
    },
    {
        "id": "ttl_02",
        "step": "02",
        "title": "False Call",
        "trader": "Mechanic",
        "location_label": "Customs",
        "objectives_en": [
            "Eliminate 5 Scavs and 1 PMC operative during 21:00–06:00 on Customs (in one raid).",
            "Hide a WI-FI Camera at the AC unit at the convenience store near the main bridge on Customs.",
            "Launch a yellow signal flare at the Shoreline transit on Customs (Sniper Roadblock, all in one raid).",
        ],
        "objectives_es": [
            "Eliminar 5 Scavs y 1 PMC entre las 21:00 y 06:00 en Customs (en una raid).",
            "Esconder una Cámara WI-FI en la unidad de aire acondicionado del kiosco cercano al puente principal de Customs.",
            "Lanzar una bengala amarilla (SP-81 o RSP-30 Yellow) en el tránsito a Shoreline (Sniper Roadblock), todo en la misma raid.",
        ],
        "items_required": ["WI-FI Camera", "Yellow flare (RSP-30 or SP-81 + 26x75 Yellow)"],
        "walkthrough_en": "Deploy to Customs during night hours (21:00–06:00) with a WI-FI Camera and a yellow signal flare. Score 5 Scav kills and 1 PMC kill, plant the camera on the AC unit behind the bridge convenience store, then step into the Shoreline transit zone by Sniper Roadblock and fire the yellow flare straight up.",
        "walkthrough_es": "Entrá a Customs de noche (21:00–06:00) llevando una Cámara WI-FI y una bengala amarilla. Conseguí 5 bajas Scav + 1 PMC, colocá la cámara en el aire acondicionado del kiosco junto al puente y dispará la bengala amarilla al cielo dentro de la zona de tránsito hacia Shoreline.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_False_Call",
    },
    {
        "id": "ttl_03",
        "step": "03",
        "title": "Clip Their Wings",
        "trader": "Mechanic",
        "location_label": "Woods -> Customs -> Shoreline",
        "objectives_en": [
            "Woods: Plant Signal jammers at the mountain weather station AND the sawmill guardhouse, then take the Transit to Customs.",
            "Customs: Plant a Signal jammer on the 2nd floor of the roadside construction site, then take the Transit to Shoreline.",
            "Shoreline: Plant a Signal jammer at the 2nd floor archives in the Health Resort admin building (all in one continuous raid chain).",
        ],
        "objectives_es": [
            "Woods: Colocar Signal Jammers en la estación meteorológica de la montaña Y en la caseta del aserradero; luego usar el Tránsito a Customs.",
            "Customs: Colocar un Signal Jammer en el 2do piso de la obra junto a la carretera; luego usar el Tránsito a Shoreline.",
            "Shoreline: Colocar un Signal Jammer en los archivos del 2do piso del edificio administrativo del Resort (todo en una sola cadena sin extraer).",
        ],
        "items_required": ["4x Signal Jammer (Mechanic LL1)", "Woods -> Customs -> Shoreline Transit"],
        "walkthrough_en": "Bring 4 Signal Jammers (keep extras in pouch). Start on Woods, jam the mountain weather station and sawmill brick guardhouse, transit via RUAF/Woods road to Customs, jam the 2nd floor of roadside Construction, transit by Sniper Roadblock to Shoreline, and plant the final jammer inside Admin 2F archives. Never extract early or progress resets.",
        "walkthrough_es": "Llevá 4 Signal Jammers. Empezá en Woods (estación de montaña + caseta del aserradero) → Tránsito a Customs (2do piso de Construcción sobre la ruta) → Tránsito a Shoreline (archivos del 2do piso del edificio Admin del Resort). No extraigas antes del último jammer o se reinicia la cadena.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_Clip_Their_Wings",
    },
    {
        "id": "ttl_04",
        "step": "04",
        "title": "Fallen Bird",
        "trader": "Mechanic",
        "location_label": "Return to Hideout",
        "objectives_en": [
            "Exit your current raid chain by extracting or dying and return to the Hideout / menu to speak with Mechanic.",
        ],
        "objectives_es": [
            "Salir de la incursión (extrayendo o muriendo) para regresar al Hideout y hablar con Mechanic.",
        ],
        "items_required": ["Return to Hideout"],
        "walkthrough_en": "Follow-up transition task right after Clip Their Wings. Simply finish/exit the Shoreline raid (extracting or dying counts) and report back to Mechanic.",
        "walkthrough_es": "Misión inmediata tras Clip Their Wings. Simplemente salí de la incursión (extraer o morir cuenta) y hablá con Mechanic para avanzar a Bite the Dust.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_Fallen_Bird",
    },
    {
        "id": "ttl_05",
        "step": "05",
        "title": "Bite the Dust",
        "trader": "Peacekeeper",
        "location_label": "Traders (Peacekeeper)",
        "objectives_en": [
            "Hand over the Amulet from Lightkeeper evidence to Peacekeeper (obtained from Mechanic's parallel task To the Light - Dangerous Ambitions).",
        ],
        "objectives_es": [
            "Entregar el Amuleto de Lightkeeper (evidencia obtenida de la tarea paralela Dangerous Ambitions) a Peacekeeper.",
        ],
        "items_required": ["Amulet from Lightkeeper", "Peacekeeper LL3+"],
        "walkthrough_en": "Complete Mechanic's Dangerous Ambitions task to obtain the Amulet from Lightkeeper, then hand it over directly to Peacekeeper via the Traders task tab.",
        "walkthrough_es": "Completá la misión Dangerous Ambitions de Mechanic para conseguir el Amuleto de Lightkeeper y entregáselo directamente a Peacekeeper.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_Bite_the_Dust",
    },
    {
        "id": "ttl_06",
        "step": "06",
        "title": "A Time to Throw Stones",
        "trader": "Mechanic",
        "location_label": "The Lab",
        "objectives_en": [
            "Eliminate 2 PMC operatives within one raid in The Lab.",
        ],
        "objectives_es": [
            "Eliminar a 2 operadores PMC en una sola incursión en The Lab.",
        ],
        "items_required": ["TerraGroup Labs access keycard", "2 PMC kills (in one raid)"],
        "walkthrough_en": "Deploy into The Lab and eliminate 2 enemy PMCs inside the same raid (no extraction required for the kills once registered, though surviving helps finish cleanly).",
        "walkthrough_es": "Desplegate en The Lab y eliminá 2 PMCs en la misma incursión.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_A_Time_to_Throw_Stones",
    },
    {
        "id": "ttl_07",
        "step": "07",
        "title": "A Time to Gather Stones",
        "trader": "Mechanic",
        "location_label": "Traders (Mechanic)",
        "objectives_en": [
            "Hand over 2 found-in-raid PMC dogtags (Level 30 or higher) to Mechanic.",
        ],
        "objectives_es": [
            "Entregar 2 dogtags de PMC Found in Raid (Nivel 30 o superior) a Mechanic.",
        ],
        "items_required": ["2x PMC Dogtag (Lv. 30+ Found in Raid)"],
        "walkthrough_en": "Turn in 2 Found-in-Raid PMC dogtags from operators level 30 or above to Mechanic via the Traders handover screen.",
        "walkthrough_es": "Entregá 2 dogtags de PMC Found in Raid nivel 30+ a Mechanic desde la pestaña de tareas.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_A_Time_to_Gather_Stones",
    },
    {
        "id": "ttl_08",
        "step": "08",
        "title": "The Other Side",
        "trader": "Mechanic",
        "location_label": "Reserve / Streets of Tarkov / Customs",
        "objectives_en": [
            "Stash TerraGroup \"Blue Folders\" materials inside any Marked Room on Reserve (RB-BK, RB-PKPM or RB-VO).",
            "Stash TerraGroup \"Blue Folders\" materials inside any Marked Room on Streets of Tarkov (Abandoned Factory or Mysterious Chek 13).",
            "Stash TerraGroup \"Blue Folders\" materials inside the Marked Room on Customs (Dorms room 314).",
        ],
        "objectives_es": [
            "Colocar una carpeta \"Blue Folders\" dentro de cualquier habitación marcada en Reserve (RB-BK, RB-PKPM o RB-VO).",
            "Colocar una carpeta \"Blue Folders\" dentro de cualquier habitación marcada en Streets of Tarkov (Abandoned Factory o Mysterious Chek 13).",
            "Colocar una carpeta \"Blue Folders\" dentro de la habitación marcada en Customs (Dorms 314).",
        ],
        "items_required": [
            "3x TerraGroup Blue Folders",
            "Reserve (RB-BK / RB-PKPM / RB-VO)",
            "Streets (Abandoned Factory / Chek 13)",
            "Customs (Dorm 314 marked key)",
        ],
        "walkthrough_en": "Bring 3 TerraGroup Blue Folders (can be kept safely in your secure container across separate raids) and marked keys for Reserve, Streets of Tarkov, and Customs (Dorm 314). Unlock one marked room per map and plant a folder inside.",
        "walkthrough_es": "Llevá 3 Blue Folders (en el contenedor seguro si hacés raids separadas) junto con una llave marcada de Reserve (RB-BK / RB-PKPM / RB-VO), una de Streets (Abandoned Factory / Chek 13) y Dorm room 314 marked key en Customs, y colocá una carpeta dentro de cada sala.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_The_Other_Side",
    },
    {
        "id": "ttl_09",
        "step": "09",
        "title": "Getting Acquainted",
        "trader": "Mechanic",
        "location_label": "Lighthouse / Hideout",
        "objectives_en": [
            "Obtain the Secure Flash drive V3 from one of its spawns at the black (southern) Chalet / Tennis court on Lighthouse.",
            "Reflash the Digital secure DSP radio transmitter using the V3 Flash drive at Intelligence Center Level 2 (Hideout power ON).",
            "Cross the mined peninsula bridge on Lighthouse with the active Encoded DSP and enter the Lighthouse building to meet Lightkeeper.",
        ],
        "objectives_es": [
            "Conseguir el Secure Flash drive V3 en el Chalet negro (sur) o cancha de tenis de Lighthouse.",
            "Codificar el transmisor de radio DSP en el Centro de Inteligencia Nivel 2 (con el generador encendido).",
            "Cruzar el puente minado en Lighthouse con el DSP codificado equipado y entrar al faro para conocer a Lightkeeper.",
        ],
        "items_required": ["Secure Flash drive V3", "Intelligence Center Lv.2", "Encoded DSP Radio Transmitter"],
        "walkthrough_en": "Check the Black Chalet laptops and tennis court tent on Lighthouse for the Secure Flash drive V3 and extract alive. Encode the DSP transmitter in Hideout (keep generator ON during craft), then equip it in your Special Slot, cross the claymore bridge without harming Zryachiy/cultists, and enter the Lighthouse.",
        "walkthrough_es": "Buscá el Secure Flash drive V3 en las laptops del Chalet sur o la carpa de la cancha de tenis en Lighthouse y extraé vivo. Codificá el DSP en Intelligence Center Nv.2 (con electricidad), equipalo en ranura especial y cruzá el puente hacia el faro sin disparar a Zryachiy ni cultistas.",
        "wiki_url": "https://escapefromtarkov.fandom.com/wiki/To_the_Light_-_Getting_Acquainted",
    },
]

LIGHTKEEPER_UNLOCK_REWARDS: List[Dict[str, str]] = [
    {
        "name": "Digital Signal Processor (DSP) Radio Transmitter",
        "source": "Getting Acquainted",
        "effect_es": "Acceso seguro a la península de Lighthouse pasando minas y Zryachiy.",
        "effect_en": "Safe passage across the mined Lighthouse bridge past Zryachiy and guards.",
        "icon_url": "/cache/gear/rew_far_forward_gps_signal_amplifier_unit.png",
    },
    {
        "name": "Microcontroller Board & LEDX Skin Transilluminator Craft",
        "source": "Information Source / Snatch",
        "effect_es": "Desbloquea crafteos de Intelligence Center y Medstation esenciales para Hideout y Kappa.",
        "effect_en": "Unlocks key Intelligence Center & Medstation crafts for Hideout and Kappa.",
        "icon_url": "/cache/gear/craft_ledx.png",
    },
    {
        "name": "Death Shadow lightweight armored mask & CQCM",
        "source": "Snatch / Trouble in the Big City",
        "effect_es": "Habilita compra de máscaras balísticas Clase 2/4 y munición de élite en Ragman/Peacekeeper.",
        "effect_en": "Unlocks Class 2/4 ballistic face masks and high-tier ammo barters via Ragman/Peacekeeper.",
        "icon_url": "/cache/gear/kappa_shroud_half_mask.png",
    },
    {
        "name": "SIG MCX-SPEAR 6.8x51mm (.277 Fury)",
        "source": "Trouble in the Big City",
        "effect_es": "Desbloquea la compra de MCX-SPEAR y munición 6.8x51 Hybrid en Peacekeeper LL4.",
        "effect_en": "Unlocks MCX-SPEAR and 6.8x51mm Hybrid purchase at Peacekeeper LL4.",
        "icon_url": "/cache/weapons/factory_spear.png",
    },
]
