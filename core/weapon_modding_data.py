"""
TarkovScope - Base de Datos de Modding de Armas y Accesorios (Gunsmith Studio)
Contiene especificaciones base de armas, catálogo completo de accesorios por ranura (slots),
valores delta de ergonomía, porcentaje de retroceso, peso y requisitos de comerciantes.
Lógica pura de negocio (Clean Architecture, sin dependencias de UI).
"""
import json
import os
import re
from typing import Dict, Any, List, Set, Tuple

from core.config import BASE_DIR, BUNDLE_DIR

# Ranuras de accesorios reconocidas en Escape from Tarkov
MOD_SLOTS = [
    ("barrel", "Cañón (Barrel)"),
    ("muzzle", "Bocacha / Silenciador (Muzzle)"),
    ("handguard", "Guardamanos (Handguard)"),
    ("foregrip", "Empuñadura Frontal (Foregrip)"),
    ("pistol_grip", "Pistolete (Pistol Grip)"),
    ("stock", "Culata (Stock)"),
    ("optic", "Mira / Óptica (Sight)"),
    ("magazine", "Cargador (Magazine)"),
    ("tactical", "Láser / Linterna (Tactical)"),
]

# Catálogo maestro de armas base configurables
MODDABLE_WEAPONS: Dict[str, Dict[str, Any]] = {
    "m4a1": {
        "id": "m4a1",
        "name": "Colt M4A1 5.56x45",
        "caliber": "5.56x45mm NATO",
        "category": "Rifles de Asalto",
        "base_ergo": 52,
        "base_recoil_v": 145,
        "base_recoil_h": 380,
        "base_weight_kg": 2.85,
        "base_velocity_ms": 887,
        "fire_rate": 800,
        "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_m4_370mm",
            "muzzle": "muzzle_m4_birdcage",
            "handguard": "hg_m4_moe",
            "foregrip": "none",
            "pistol_grip": "pg_std_ar",
            "stock": "stock_colt_buff",
            "optic": "optic_eotech_exps3",
            "magazine": "mag_stanag_30",
            "tactical": "none",
        },
        "presets": {
            "Meta Laser Recoil": {
                "barrel": "barrel_m4_406mm",
                "muzzle": "muzzle_m4_wave",
                "handguard": "hg_m4_mk16",
                "foregrip": "fg_fortis_shift",
                "pistol_grip": "pg_gral_s",
                "stock": "stock_moe_pad",
                "optic": "optic_vortex_razor",
                "magazine": "mag_pmag_30",
                "tactical": "tac_steiner_lastac",
            },
            "Budget LL2 Runner": {
                "barrel": "barrel_m4_370mm",
                "muzzle": "muzzle_m4_birdcage",
                "handguard": "hg_m4_moe",
                "foregrip": "fg_magpul_rvg",
                "pistol_grip": "pg_magpul_moe_ar",
                "stock": "stock_magpul_ctr",
                "optic": "optic_eotech_exps3",
                "magazine": "mag_stanag_30",
                "tactical": "none",
            },
            "CQC High Ergonomics": {
                "barrel": "barrel_m4_260mm",
                "muzzle": "muzzle_m4_thunderbeast",
                "handguard": "hg_m4_ris2",
                "foregrip": "fg_bcm_gunfighter",
                "pistol_grip": "pg_ergo_deluxe",
                "stock": "stock_sopmod",
                "optic": "optic_aimpoint_t1",
                "magazine": "mag_pmag_30",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "ak74n": {
        "id": "ak74n",
        "name": "Kalashnikov AK-74N 5.45x39",
        "caliber": "5.45x39mm",
        "category": "Rifles de Asalto",
        "base_ergo": 46,
        "base_recoil_v": 158,
        "base_recoil_h": 360,
        "base_weight_kg": 3.40,
        "base_velocity_ms": 910,
        "fire_rate": 650,
        "effective_dist_m": 625,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_ak74_std",
            "muzzle": "muzzle_ak_dtk1",
            "handguard": "hg_ak_b10m",
            "foregrip": "none",
            "pistol_grip": "pg_ak_std",
            "stock": "stock_ak_pt1",
            "optic": "optic_pk06",
            "magazine": "mag_ak_std_30",
            "tactical": "none",
        },
        "presets": {
            "Meta Zenit B-30 / PT-3": {
                "barrel": "barrel_ak74_std",
                "muzzle": "muzzle_ak_waffel",
                "handguard": "hg_ak_b30",
                "foregrip": "fg_zenit_rk2",
                "pistol_grip": "pg_ak_rk3",
                "stock": "stock_ak_pt3",
                "optic": "optic_valday",
                "magazine": "mag_ak_rpk_60",
                "tactical": "tac_holosun_ls321",
            },
            "Budget Prapor LL2": {
                "barrel": "barrel_ak74_std",
                "muzzle": "muzzle_ak_rotor43",
                "handguard": "hg_ak_b10m",
                "foregrip": "fg_magpul_rvg",
                "pistol_grip": "pg_ak_rk3",
                "stock": "stock_ak_pt1",
                "optic": "optic_okp7",
                "magazine": "mag_ak_std_30",
                "tactical": "tac_steiner_lastac",
            }
        }
    },
    "spear": {
        "id": "spear",
        "name": "SIG MCX SPEAR 6.8x51 (.277)",
        "caliber": "6.8x51mm / .277 FURY",
        "category": "Rifles de Asalto",
        "base_ergo": 58,
        "base_recoil_v": 135,
        "base_recoil_h": 310,
        "base_weight_kg": 3.65,
        "base_velocity_ms": 915,
        "fire_rate": 800,
        "effective_dist_m": 800,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_spear_13in",
            "muzzle": "muzzle_spear_slx",
            "handguard": "hg_spear_std",
            "foregrip": "fg_bcm_gunfighter",
            "pistol_grip": "pg_stark_ar",
            "stock": "stock_sopmod",
            "optic": "optic_vortex_razor",
            "magazine": "mag_spear_20",
            "tactical": "tac_an_peq15",
        },
        "presets": {
            "Meta Hybrid Suppressed": {
                "barrel": "barrel_spear_13in",
                "muzzle": "muzzle_spear_slx",
                "handguard": "hg_spear_std",
                "foregrip": "fg_se5_express",
                "pistol_grip": "pg_gral_s",
                "stock": "stock_magpul_prs",
                "optic": "optic_vortex_razor",
                "magazine": "mag_spear_25",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "sa58": {
        "id": "sa58",
        "name": "DSA SA-58 OSW 7.62x51",
        "caliber": "7.62x51mm NATO",
        "category": "Rifles de Asalto",
        "base_ergo": 40,
        "base_recoil_v": 230,
        "base_recoil_h": 460,
        "base_weight_kg": 4.10,
        "base_velocity_ms": 780,
        "fire_rate": 700,
        "effective_dist_m": 600,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_sa58_11in",
            "muzzle": "muzzle_sa58_prs",
            "handguard": "hg_sa58_quad",
            "foregrip": "fg_magpul_rvg",
            "pistol_grip": "pg_ergo_deluxe",
            "stock": "stock_magpul_prs",
            "optic": "optic_eotech_exps3",
            "magazine": "mag_sa58_20",
            "tactical": "tac_steiner_lastac",
        },
        "presets": {
            "Meta Long Heavy Hitter": {
                "barrel": "barrel_sa58_21in",
                "muzzle": "muzzle_sa58_prs",
                "handguard": "hg_sa58_quad",
                "foregrip": "fg_zenit_rk2",
                "pistol_grip": "pg_gral_s",
                "stock": "stock_magpul_prs",
                "optic": "optic_vortex_razor",
                "magazine": "mag_sa58_30",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "mp133": {
        "id": "mp133",
        "name": "Baikal MP-133 12/70",
        "caliber": "12/70 Escopeta",
        "category": "Escopetas",
        "base_ergo": 44,
        "base_recoil_v": 340,
        "base_recoil_h": 480,
        "base_weight_kg": 3.10,
        "base_velocity_ms": 390,
        "fire_rate": 40,
        "effective_dist_m": 70,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_mp133_510mm",
            "muzzle": "muzzle_mp133_gk02",
            "handguard": "hg_mp133_cust",
            "foregrip": "fg_magpul_rvg",
            "pistol_grip": "none",
            "stock": "stock_mp133_std",
            "optic": "optic_pk06",
            "magazine": "mag_mp133_6",
            "tactical": "tac_steiner_lastac",
        },
        "presets": {
            "Gunsmith Part 1 (Mechanic)": {
                "barrel": "barrel_mp133_510mm",
                "muzzle": "muzzle_mp133_gk02",
                "handguard": "hg_mp133_cust",
                "foregrip": "fg_magpul_rvg",
                "pistol_grip": "pg_mp133_pistol",
                "stock": "stock_mp133_poly",
                "optic": "none",
                "magazine": "mag_mp133_6",
                "tactical": "tac_steiner_lastac",
            },
            "Salvo 12 Suppressed": {
                "barrel": "barrel_mp133_660mm",
                "muzzle": "muzzle_mp133_salvo",
                "handguard": "hg_mp133_cust",
                "foregrip": "fg_fortis_shift",
                "pistol_grip": "pg_mp133_pistol",
                "stock": "stock_mp133_poly",
                "optic": "optic_eotech_exps3",
                "magazine": "mag_mp133_8",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "vector45": {
        "id": "vector45",
        "name": "KRISS Vector Gen II .45 ACP",
        "caliber": ".45 ACP",
        "category": "Subfusiles (SMG)",
        "base_ergo": 64,
        "base_recoil_v": 95,
        "base_recoil_h": 220,
        "base_weight_kg": 2.80,
        "base_velocity_ms": 320,
        "fire_rate": 1100,
        "effective_dist_m": 200,
        "supported_slots": ["barrel", "muzzle", "foregrip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_vector_std",
            "muzzle": "muzzle_vector_silencer",
            "handguard": "none",
            "foregrip": "fg_bcm_gunfighter",
            "pistol_grip": "none",
            "stock": "stock_vector_std",
            "optic": "optic_aimpoint_t1",
            "magazine": "mag_vector_30",
            "tactical": "tac_steiner_lastac",
        },
        "presets": {
            "Laser Beam Factory CQC": {
                "barrel": "barrel_vector_std",
                "muzzle": "muzzle_vector_silencer",
                "handguard": "none",
                "foregrip": "fg_fortis_shift",
                "pistol_grip": "none",
                "stock": "stock_vector_std",
                "optic": "optic_eotech_exps3",
                "magazine": "mag_vector_30",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "dvl10": {
        "id": "dvl10",
        "name": "Lobaev Arms DVL-10 Urbana 7.62x51",
        "caliber": "7.62x51mm NATO",
        "category": "Francotirador (Bolt)",
        "base_ergo": 38,
        "base_recoil_v": 110,
        "base_recoil_h": 240,
        "base_weight_kg": 4.80,
        "base_velocity_ms": 840,
        "fire_rate": 30,
        "effective_dist_m": 1000,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_dvl_integral",
            "muzzle": "none",
            "handguard": "none",
            "foregrip": "none",
            "pistol_grip": "pg_ergo_deluxe",
            "stock": "stock_dvl_folding",
            "optic": "optic_schmidt_bender",
            "magazine": "mag_dvl_10",
            "tactical": "none",
        },
        "presets": {
            "Saboteur Stealth Sniper": {
                "barrel": "barrel_dvl_integral",
                "muzzle": "none",
                "handguard": "none",
                "foregrip": "none",
                "pistol_grip": "pg_gral_s",
                "stock": "stock_dvl_folding",
                "optic": "optic_vortex_razor",
                "magazine": "mag_dvl_10",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "famas_g2": {
        "id": "famas_g2",
        "name": "GIAT FAMAS G2 5.56x45",
        "caliber": "5.56x45mm NATO",
        "category": "Rifles de Asalto",
        "base_ergo": 48,
        "base_recoil_v": 98,
        "base_recoil_h": 265,
        "base_weight_kg": 3.80,
        "base_velocity_ms": 925,
        "fire_rate": 1050,
        "effective_dist_m": 450,
        "supported_slots": ["muzzle", "foregrip", "optic", "magazine", "tactical"],
        "default_slots": {
            "muzzle": "muzzle_m4_birdcage",
            "foregrip": "none",
            "optic": "optic_eotech_exps3",
            "magazine": "mag_stanag_30",
            "tactical": "none",
        },
        "presets": {
            "CQB Laser 1050 RPM": {
                "muzzle": "muzzle_surefire_rc2",
                "foregrip": "fg_fortis_shift",
                "optic": "optic_eotech_exps3",
                "magazine": "mag_pmag_30",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "hk_g3_sef": {
        "id": "hk_g3_sef",
        "name": "HK G3 SEF 7.62x51",
        "caliber": "7.62x51mm NATO",
        "category": "Rifles de Batalla",
        "base_ergo": 61,
        "base_recoil_v": 108,
        "base_recoil_h": 250,
        "base_weight_kg": 4.10,
        "base_velocity_ms": 800,
        "fire_rate": 600,
        "effective_dist_m": 650,
        "supported_slots": ["muzzle", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "muzzle": "muzzle_sa58_prs",
            "foregrip": "none",
            "pistol_grip": "pg_std_ar",
            "stock": "stock_magpul_ctr",
            "optic": "optic_eotech_exps3",
            "magazine": "mag_sa58_20",
            "tactical": "none",
        },
        "presets": {
            "SPUHR Battle Rifle": {
                "muzzle": "muzzle_kac_qdc_762",
                "foregrip": "fg_magpul_rvg",
                "pistol_grip": "pg_magpul_moe_ar",
                "stock": "stock_moe_pad",
                "optic": "optic_vortex_razor",
                "magazine": "mag_sa58_30",
                "tactical": "tac_steiner_lastac",
            }
        }
    },
    "hk_417a2": {
        "id": "hk_417a2",
        "name": "HK 417A2 7.62x51",
        "caliber": "7.62x51mm NATO",
        "category": "Rifles de Batalla",
        "base_ergo": 63,
        "base_recoil_v": 81,
        "base_recoil_h": 215,
        "base_weight_kg": 4.35,
        "base_velocity_ms": 810,
        "fire_rate": 600,
        "effective_dist_m": 700,
        "supported_slots": ["muzzle", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "muzzle": "muzzle_kac_qdc_762",
            "foregrip": "none",
            "pistol_grip": "pg_magpul_moe_ar",
            "stock": "stock_magpul_ctr",
            "optic": "optic_vortex_razor",
            "magazine": "mag_spear_20",
            "tactical": "none",
        },
        "presets": {
            "Meta Low Recoil 7.62": {
                "muzzle": "muzzle_kac_qdc_762",
                "foregrip": "fg_fortis_shift",
                "pistol_grip": "pg_magpul_moe_ar",
                "stock": "stock_moe_pad",
                "optic": "optic_vortex_razor",
                "magazine": "mag_spear_20",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "mk47": {
        "id": "mk47",
        "name": "CMMG Mk47 Mutant 7.62x39",
        "caliber": "7.62x39mm",
        "category": "Rifles de Asalto",
        "base_ergo": 50,
        "base_recoil_v": 175,
        "base_recoil_h": 390,
        "base_weight_kg": 3.30,
        "base_velocity_ms": 730,
        "fire_rate": 650,
        "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {
            "barrel": "barrel_mk47_406mm",
            "muzzle": "muzzle_mk47_brake",
            "handguard": "hg_mk47_std",
            "foregrip": "fg_bcm_gunfighter",
            "pistol_grip": "pg_magpul_moe_ar",
            "stock": "stock_magpul_ctr",
            "optic": "optic_eotech_exps3",
            "magazine": "mag_ak_std_30",
            "tactical": "tac_steiner_lastac",
        },
        "presets": {
            "Meta PRS QDC Mutant": {
                "barrel": "barrel_mk47_406mm",
                "muzzle": "muzzle_sa58_prs",
                "handguard": "hg_mk47_std",
                "foregrip": "fg_fortis_shift",
                "pistol_grip": "pg_gral_s",
                "stock": "stock_moe_pad",
                "optic": "optic_vortex_razor",
                "magazine": "mag_ak_rpk_60",
                "tactical": "tac_an_peq15",
            }
        }
    },
    "hk416": {
        "id": "hk416", "name": "HK 416A5 5.56x45", "caliber": "5.56x45mm NATO", "category": "Rifles de Asalto",
        "base_ergo": 54, "base_recoil_v": 152, "base_recoil_h": 365, "base_weight_kg": 3.10, "base_velocity_ms": 880, "fire_rate": 850, "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_m4_370mm", "muzzle": "muzzle_m4_birdcage", "handguard": "hg_m4_ris2", "foregrip": "none", "pistol_grip": "pg_std_ar", "stock": "stock_colt_buff", "optic": "optic_eotech_exps3", "magazine": "mag_stanag_30", "tactical": "none"},
        "presets": {"Meta 850 RPM": {"barrel": "barrel_m4_406mm", "muzzle": "muzzle_m4_wave", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_vortex_razor", "magazine": "mag_pmag_d60", "tactical": "tac_an_peq15"}},
    },
    "rd704": {
        "id": "rd704", "name": "Rifle Dynamics RD-704 7.62x39", "caliber": "7.62x39mm", "category": "Rifles de Asalto",
        "base_ergo": 52, "base_recoil_v": 168, "base_recoil_h": 382, "base_weight_kg": 3.25, "base_velocity_ms": 720, "fire_rate": 600, "effective_dist_m": 450,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_mk47_406mm", "muzzle": "muzzle_ak_dtk1", "handguard": "hg_ak_b10m", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ak_rk3", "stock": "stock_magpul_ctr", "optic": "optic_aimpoint_t1", "magazine": "mag_ak_std_30", "tactical": "tac_steiner_lastac"},
        "presets": {"Meta CQC 7.62": {"barrel": "barrel_mk47_406mm", "muzzle": "muzzle_sa58_prs", "handguard": "hg_mk47_std", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_eotech_exps3", "magazine": "mag_ak_rpk_60", "tactical": "tac_an_peq15"}},
    },
    "akm": {
        "id": "akm", "name": "Kalashnikov AKM 7.62x39", "caliber": "7.62x39mm", "category": "Rifles de Asalto",
        "base_ergo": 42, "base_recoil_v": 195, "base_recoil_h": 415, "base_weight_kg": 3.30, "base_velocity_ms": 715, "fire_rate": 600, "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_dtk1", "handguard": "hg_ak_b10m", "foregrip": "none", "pistol_grip": "pg_ak_std", "stock": "stock_ak_pt1", "optic": "optic_okp7", "magazine": "mag_ak_std_30", "tactical": "none"},
        "presets": {"Zenitco PS/BP": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_waffel", "handguard": "hg_ak_b10m", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_eotech_exps3", "magazine": "mag_ak_rpk_60", "tactical": "tac_an_peq15"}},
    },
    "ak101": {
        "id": "ak101", "name": "Kalashnikov AK-101 5.56x45", "caliber": "5.56x45mm NATO", "category": "Rifles de Asalto",
        "base_ergo": 47, "base_recoil_v": 152, "base_recoil_h": 355, "base_weight_kg": 3.45, "base_velocity_ms": 910, "fire_rate": 650, "effective_dist_m": 600,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_dtk1", "handguard": "hg_ak_b10m", "foregrip": "none", "pistol_grip": "pg_ak_std", "stock": "stock_ak_pt1", "optic": "optic_aimpoint_t1", "magazine": "mag_stanag_30", "tactical": "none"},
        "presets": {"Laser 5.56 AK": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_waffel", "handguard": "hg_ak_b10m", "foregrip": "fg_bcm_gunfighter", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_vortex_razor", "magazine": "mag_pmag_30", "tactical": "tac_an_peq15"}},
    },
    "ak103": {
        "id": "ak103", "name": "Kalashnikov AK-103 7.62x39", "caliber": "7.62x39mm", "category": "Rifles de Asalto",
        "base_ergo": 45, "base_recoil_v": 185, "base_recoil_h": 395, "base_weight_kg": 3.40, "base_velocity_ms": 715, "fire_rate": 600, "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_dtk1", "handguard": "hg_ak_b10m", "foregrip": "none", "pistol_grip": "pg_ak_std", "stock": "stock_ak_pt1", "optic": "optic_eotech_exps3", "magazine": "mag_ak_std_30", "tactical": "none"},
        "presets": {"Meta AK-103": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_waffel", "handguard": "hg_ak_b10m", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_vortex_razor", "magazine": "mag_ak_rpk_60", "tactical": "tac_an_peq15"}},
    },
    "ak12": {
        "id": "ak12", "name": "Kalashnikov AK-12 5.45x39", "caliber": "5.45x39mm", "category": "Rifles de Asalto",
        "base_ergo": 53, "base_recoil_v": 148, "base_recoil_h": 340, "base_weight_kg": 3.30, "base_velocity_ms": 900, "fire_rate": 700, "effective_dist_m": 600,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_dtk1", "handguard": "hg_ak_b10m", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_eotech_exps3", "magazine": "mag_ak_std_30", "tactical": "tac_steiner_lastac"},
        "presets": {"Modern 5.45": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_waffel", "handguard": "hg_ak_b10m", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_valday", "magazine": "mag_ak_rpk_60", "tactical": "tac_an_peq15"}},
    },
    "scar_l": {
        "id": "scar_l", "name": "FN SCAR-L 5.56x45", "caliber": "5.56x45mm NATO", "category": "Rifles de Asalto",
        "base_ergo": 55, "base_recoil_v": 146, "base_recoil_h": 350, "base_weight_kg": 3.30, "base_velocity_ms": 870, "fire_rate": 650, "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_m4_370mm", "muzzle": "muzzle_m4_birdcage", "handguard": "hg_m4_moe", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_magpul_moe_ar", "stock": "stock_sopmod", "optic": "optic_eotech_exps3", "magazine": "mag_stanag_30", "tactical": "none"},
        "presets": {"Low Recoil SCAR-L": {"barrel": "barrel_m4_406mm", "muzzle": "muzzle_m4_wave", "handguard": "hg_m4_mk16", "foregrip": "fg_bcm_gunfighter", "pistol_grip": "pg_gral_s", "stock": "stock_sopmod", "optic": "optic_vortex_razor", "magazine": "mag_pmag_d60", "tactical": "tac_an_peq15"}},
    },
    "scar_h": {
        "id": "scar_h", "name": "FN SCAR-H 7.62x51", "caliber": "7.62x51mm NATO", "category": "Rifles de Asalto",
        "base_ergo": 46, "base_recoil_v": 195, "base_recoil_h": 420, "base_weight_kg": 3.70, "base_velocity_ms": 800, "fire_rate": 600, "effective_dist_m": 700,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_sa58_11in", "muzzle": "muzzle_sa58_prs", "handguard": "hg_m4_ris2", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_magpul_moe_ar", "stock": "stock_sopmod", "optic": "optic_vortex_razor", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"},
        "presets": {"Long Range .308": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_schmidt_bender", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"}},
    },
    "mdr_556": {
        "id": "mdr_556", "name": "Desert Tech MDR 5.56x45", "caliber": "5.56x45mm NATO", "category": "Rifles de Asalto",
        "base_ergo": 62, "base_recoil_v": 138, "base_recoil_h": 340, "base_weight_kg": 3.15, "base_velocity_ms": 885, "fire_rate": 650, "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "foregrip", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_m4_406mm", "muzzle": "muzzle_m4_birdcage", "foregrip": "fg_magpul_rvg", "optic": "optic_eotech_exps3", "magazine": "mag_stanag_30", "tactical": "none"},
        "presets": {"Bullpup Ergo": {"barrel": "barrel_m4_406mm", "muzzle": "muzzle_m4_wave", "foregrip": "fg_fortis_shift", "optic": "optic_vortex_razor", "magazine": "mag_pmag_30", "tactical": "tac_an_peq15"}},
    },
    "mdr_762": {
        "id": "mdr_762", "name": "Desert Tech MDR 7.62x51", "caliber": "7.62x51mm NATO", "category": "Rifles de Asalto",
        "base_ergo": 58, "base_recoil_v": 176, "base_recoil_h": 390, "base_weight_kg": 3.45, "base_velocity_ms": 810, "fire_rate": 650, "effective_dist_m": 600,
        "supported_slots": ["barrel", "muzzle", "foregrip", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_sa58_11in", "muzzle": "muzzle_sa58_prs", "foregrip": "fg_bcm_gunfighter", "optic": "optic_eotech_exps3", "magazine": "mag_sa58_20", "tactical": "tac_steiner_lastac"},
        "presets": {"Meta Black MDR": {"barrel": "barrel_sa58_11in", "muzzle": "muzzle_sa58_prs", "foregrip": "fg_fortis_shift", "optic": "optic_vortex_razor", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"}},
    },
    "mcx300": {
        "id": "mcx300", "name": "SIG MCX .300 Blackout", "caliber": ".300 Blackout", "category": "Rifles de Asalto",
        "base_ergo": 56, "base_recoil_v": 150, "base_recoil_h": 360, "base_weight_kg": 2.95, "base_velocity_ms": 620, "fire_rate": 800, "effective_dist_m": 350,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_m4_260mm", "muzzle": "muzzle_m4_thunderbeast", "handguard": "hg_m4_mk16", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_magpul_moe_ar", "stock": "stock_magpul_ctr", "optic": "optic_eotech_exps3", "magazine": "mag_pmag_30", "tactical": "tac_an_peq15"},
        "presets": {"CBJ CQC Meta": {"barrel": "barrel_m4_260mm", "muzzle": "muzzle_m4_wave", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_aimpoint_t1", "magazine": "mag_pmag_d60", "tactical": "tac_an_peq15"}},
    },
    "vss": {
        "id": "vss", "name": "VSS Vintorez 9x39", "caliber": "9x39mm", "category": "Rifles de Tirador (DMR)",
        "base_ergo": 52, "base_recoil_v": 122, "base_recoil_h": 295, "base_weight_kg": 2.60, "base_velocity_ms": 290, "fire_rate": 900, "effective_dist_m": 400,
        "supported_slots": ["foregrip", "optic", "magazine", "tactical"],
        "default_slots": {"foregrip": "none", "optic": "optic_okp7", "magazine": "mag_ak_std_30", "tactical": "none"},
        "presets": {"900 RPM SPP": {"foregrip": "fg_fortis_shift", "optic": "optic_eotech_exps3", "magazine": "mag_ak_std_30", "tactical": "tac_an_peq15"}},
    },
    "asval": {
        "id": "asval", "name": "AS VAL 9x39", "caliber": "9x39mm", "category": "Rifles de Asalto",
        "base_ergo": 54, "base_recoil_v": 120, "base_recoil_h": 290, "base_weight_kg": 2.55, "base_velocity_ms": 295, "fire_rate": 900, "effective_dist_m": 400,
        "supported_slots": ["foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"foregrip": "none", "pistol_grip": "pg_ak_std", "stock": "stock_ak_pt1", "optic": "optic_pk06", "magazine": "mag_ak_std_30", "tactical": "none"},
        "presets": {"Meta AS VAL": {"foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_aimpoint_t1", "magazine": "mag_ak_std_30", "tactical": "tac_an_peq15"}},
    },
    "tx15": {
        "id": "tx15", "name": "Lone Star TX-15 DML 5.56x45", "caliber": "5.56x45mm NATO", "category": "Carabinas",
        "base_ergo": 58, "base_recoil_v": 135, "base_recoil_h": 340, "base_weight_kg": 2.90, "base_velocity_ms": 905, "fire_rate": 800, "effective_dist_m": 600,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_m4_406mm", "muzzle": "muzzle_m4_birdcage", "handguard": "hg_m4_mk16", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ergo_deluxe", "stock": "stock_magpul_ctr", "optic": "optic_vortex_razor", "magazine": "mag_pmag_30", "tactical": "none"},
        "presets": {"DMR 5.56": {"barrel": "barrel_m4_406mm", "muzzle": "muzzle_m4_wave", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_vortex_razor", "magazine": "mag_pmag_30", "tactical": "tac_an_peq15"}},
    },
    "adar": {
        "id": "adar", "name": "ADAR 2-15 5.56x45", "caliber": "5.56x45mm NATO", "category": "Carabinas",
        "base_ergo": 50, "base_recoil_v": 148, "base_recoil_h": 365, "base_weight_kg": 2.95, "base_velocity_ms": 880, "fire_rate": 800, "effective_dist_m": 500,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_m4_370mm", "muzzle": "muzzle_m4_birdcage", "handguard": "hg_m4_moe", "foregrip": "none", "pistol_grip": "pg_std_ar", "stock": "stock_colt_buff", "optic": "optic_aimpoint_t1", "magazine": "mag_stanag_30", "tactical": "none"},
        "presets": {"Budget Early Wipe": {"barrel": "barrel_m4_370mm", "muzzle": "muzzle_m4_birdcage", "handguard": "hg_m4_moe", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_magpul_moe_ar", "stock": "stock_magpul_ctr", "optic": "optic_eotech_exps3", "magazine": "mag_pmag_30", "tactical": "none"}},
    },
    "sks": {
        "id": "sks", "name": "Molot OP-SKS 7.62x39", "caliber": "7.62x39mm", "category": "Carabinas",
        "base_ergo": 46, "base_recoil_v": 165, "base_recoil_h": 370, "base_weight_kg": 3.85, "base_velocity_ms": 735, "fire_rate": 40, "effective_dist_m": 400,
        "supported_slots": ["muzzle", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"muzzle": "none", "foregrip": "none", "pistol_grip": "none", "stock": "stock_mp133_std", "optic": "optic_okp7", "magazine": "mag_ak_std_30", "tactical": "none"},
        "presets": {"Tapco SKS": {"muzzle": "muzzle_ak_waffel", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_magpul_moe_ar", "stock": "stock_magpul_ctr", "optic": "optic_valday", "magazine": "mag_ak_std_30", "tactical": "tac_steiner_lastac"}},
    },
    "mp7a2": {
        "id": "mp7a2", "name": "HK MP7A2 4.6x30", "caliber": "4.6x30mm HK", "category": "Subfusiles (SMG)",
        "base_ergo": 72, "base_recoil_v": 98, "base_recoil_h": 245, "base_weight_kg": 1.90, "base_velocity_ms": 720, "fire_rate": 950, "effective_dist_m": 200,
        "supported_slots": ["muzzle", "foregrip", "optic", "magazine", "tactical"],
        "default_slots": {"muzzle": "none", "foregrip": "fg_magpul_rvg", "optic": "optic_aimpoint_t1", "magazine": "mag_vector_30", "tactical": "tac_an_peq15"},
        "presets": {"Meta 950 RPM CQC": {"muzzle": "muzzle_m4_wave", "foregrip": "fg_fortis_shift", "optic": "optic_eotech_exps3", "magazine": "mag_vector_30", "tactical": "tac_an_peq15"}},
    },
    "p90": {
        "id": "p90", "name": "FN P90 5.7x28", "caliber": "5.7x28mm FN", "category": "Subfusiles (SMG)",
        "base_ergo": 68, "base_recoil_v": 102, "base_recoil_h": 255, "base_weight_kg": 2.60, "base_velocity_ms": 715, "fire_rate": 900, "effective_dist_m": 200,
        "supported_slots": ["muzzle", "optic", "tactical"],
        "default_slots": {"muzzle": "none", "optic": "optic_pk06", "tactical": "none"},
        "presets": {"SS190 Silenced": {"muzzle": "muzzle_m4_thunderbeast", "optic": "optic_aimpoint_t1", "tactical": "tac_an_peq15"}},
    },
    "mpx": {
        "id": "mpx", "name": "SIG MPX 9x19", "caliber": "9x19mm Parabellum", "category": "Subfusiles (SMG)",
        "base_ergo": 70, "base_recoil_v": 96, "base_recoil_h": 240, "base_weight_kg": 2.40, "base_velocity_ms": 400, "fire_rate": 850, "effective_dist_m": 150,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_vector_std", "muzzle": "none", "handguard": "hg_m4_moe", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_magpul_moe_ar", "stock": "stock_vector_std", "optic": "optic_eotech_exps3", "magazine": "mag_vector_30", "tactical": "tac_steiner_lastac"},
        "presets": {"Zero Recoil 9x19": {"barrel": "barrel_vector_std", "muzzle": "muzzle_m4_wave", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_aimpoint_t1", "magazine": "mag_vector_30", "tactical": "tac_an_peq15"}},
    },
    "mp5": {
        "id": "mp5", "name": "HK MP5 9x19", "caliber": "9x19mm Parabellum", "category": "Subfusiles (SMG)",
        "base_ergo": 64, "base_recoil_v": 105, "base_recoil_h": 265, "base_weight_kg": 2.54, "base_velocity_ms": 400, "fire_rate": 800, "effective_dist_m": 150,
        "supported_slots": ["muzzle", "foregrip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"muzzle": "none", "foregrip": "none", "stock": "stock_vector_std", "optic": "optic_pk06", "magazine": "mag_vector_30", "tactical": "none"},
        "presets": {"MP5SD Táctico": {"muzzle": "muzzle_m4_thunderbeast", "foregrip": "fg_bcm_gunfighter", "stock": "stock_vector_std", "optic": "optic_aimpoint_t1", "magazine": "mag_vector_30", "tactical": "tac_steiner_lastac"}},
    },
    "pp19": {
        "id": "pp19", "name": "PP-19-01 Vityaz 9x19", "caliber": "9x19mm Parabellum", "category": "Subfusiles (SMG)",
        "base_ergo": 60, "base_recoil_v": 112, "base_recoil_h": 275, "base_weight_kg": 2.90, "base_velocity_ms": 380, "fire_rate": 700, "effective_dist_m": 150,
        "supported_slots": ["muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"muzzle": "muzzle_ak_dtk1", "handguard": "hg_ak_b10m", "foregrip": "none", "pistol_grip": "pg_ak_std", "stock": "stock_ak_pt1", "optic": "optic_pk06", "magazine": "mag_vector_30", "tactical": "none"},
        "presets": {"Zenitco Vityaz": {"muzzle": "muzzle_ak_rotor43", "handguard": "hg_ak_b10m", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_aimpoint_t1", "magazine": "mag_vector_30", "tactical": "tac_steiner_lastac"}},
    },
    "sr25": {
        "id": "sr25", "name": "Knight's Armament SR-25 7.62x51", "caliber": "7.62x51mm NATO", "category": "Rifles de Tirador (DMR)",
        "base_ergo": 52, "base_recoil_v": 162, "base_recoil_h": 360, "base_weight_kg": 3.55, "base_velocity_ms": 840, "fire_rate": 700, "effective_dist_m": 800,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "handguard": "hg_m4_mk16", "foregrip": "fg_bcm_gunfighter", "pistol_grip": "pg_ergo_deluxe", "stock": "stock_magpul_prs", "optic": "optic_vortex_razor", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"},
        "presets": {"Meta M61 DMR": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_vortex_razor", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"}},
    },
    "rsass": {
        "id": "rsass", "name": "Remington R11 RSASS 7.62x51", "caliber": "7.62x51mm NATO", "category": "Rifles de Tirador (DMR)",
        "base_ergo": 50, "base_recoil_v": 158, "base_recoil_h": 350, "base_weight_kg": 4.10, "base_velocity_ms": 845, "fire_rate": 700, "effective_dist_m": 800,
        "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "handguard": "hg_m4_mk16", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ergo_deluxe", "stock": "stock_magpul_prs", "optic": "optic_schmidt_bender", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"},
        "presets": {"Gunsmith RSASS": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_magpul_prs", "optic": "optic_vortex_razor", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"}},
    },
    "m1a": {
        "id": "m1a", "name": "Springfield M1A 7.62x51", "caliber": "7.62x51mm NATO", "category": "Rifles de Tirador (DMR)",
        "base_ergo": 46, "base_recoil_v": 172, "base_recoil_h": 385, "base_weight_kg": 4.20, "base_velocity_ms": 850, "fire_rate": 700, "effective_dist_m": 800,
        "supported_slots": ["barrel", "muzzle", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_magpul_moe_ar", "stock": "stock_magpul_prs", "optic": "optic_valday", "magazine": "mag_sa58_20", "tactical": "none"},
        "presets": {"SASS Thermal/LPVO": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_vortex_razor", "magazine": "mag_sa58_30", "tactical": "tac_an_peq15"}},
    },
    "svds": {
        "id": "svds", "name": "Kalashnikov SVDS 7.62x54R", "caliber": "7.62x54mm R", "category": "Rifles de Tirador (DMR)",
        "base_ergo": 40, "base_recoil_v": 210, "base_recoil_h": 440, "base_weight_kg": 4.50, "base_velocity_ms": 830, "fire_rate": 700, "effective_dist_m": 1000,
        "supported_slots": ["muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"muzzle": "muzzle_ak_rotor43", "handguard": "hg_ak_b10m", "foregrip": "none", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_valday", "magazine": "mag_dvl_10", "tactical": "none"},
        "presets": {"Punisher Pt.6": {"muzzle": "muzzle_ak_rotor43", "handguard": "hg_ak_b10m", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_vortex_razor", "magazine": "mag_dvl_10", "tactical": "tac_an_peq15"}},
    },
    "axmc": {
        "id": "axmc", "name": "Accuracy International AXMC .338 LM", "caliber": ".338 Lapua Magnum", "category": "Francotirador (Bolt)",
        "base_ergo": 38, "base_recoil_v": 310, "base_recoil_h": 540, "base_weight_kg": 6.60, "base_velocity_ms": 930, "fire_rate": 30, "effective_dist_m": 1500,
        "supported_slots": ["muzzle", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"muzzle": "muzzle_sa58_prs", "foregrip": "none", "pistol_grip": "pg_ergo_deluxe", "stock": "stock_dvl_folding", "optic": "optic_schmidt_bender", "magazine": "mag_dvl_10", "tactical": "tac_an_peq15"},
        "presets": {"Zryachiy Hunter .338": {"muzzle": "muzzle_sa58_prs", "foregrip": "fg_bcm_gunfighter", "pistol_grip": "pg_gral_s", "stock": "stock_dvl_folding", "optic": "optic_schmidt_bender", "magazine": "mag_dvl_10", "tactical": "tac_an_peq15"}},
    },
    "m700": {
        "id": "m700", "name": "Remington Model 700 7.62x51", "caliber": "7.62x51mm NATO", "category": "Francotirador (Bolt)",
        "base_ergo": 44, "base_recoil_v": 225, "base_recoil_h": 450, "base_weight_kg": 4.00, "base_velocity_ms": 840, "fire_rate": 30, "effective_dist_m": 1000,
        "supported_slots": ["barrel", "muzzle", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "pistol_grip": "pg_ergo_deluxe", "stock": "stock_magpul_prs", "optic": "optic_vortex_razor", "magazine": "mag_dvl_10", "tactical": "none"},
        "presets": {"Shooter Born in Heaven": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "pistol_grip": "pg_gral_s", "stock": "stock_magpul_prs", "optic": "optic_schmidt_bender", "magazine": "mag_dvl_10", "tactical": "tac_an_peq15"}},
    },
    "saiga12": {
        "id": "saiga12", "name": "Saiga-12ga ver.10 12/76", "caliber": "12/76 Gauge", "category": "Escopetas",
        "base_ergo": 48, "base_recoil_v": 285, "base_recoil_h": 460, "base_weight_kg": 3.60, "base_velocity_ms": 415, "fire_rate": 40, "effective_dist_m": 70,
        "supported_slots": ["muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"muzzle": "none", "handguard": "hg_ak_b10m", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt1", "optic": "optic_pk06", "magazine": "mag_mp133_8", "tactical": "tac_steiner_lastac"},
        "presets": {"Flechette Spam": {"muzzle": "muzzle_ak_rotor43", "handguard": "hg_ak_b10m", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_aimpoint_t1", "magazine": "mag_mp133_8", "tactical": "tac_an_peq15"}},
    },
    "rpk16": {
        "id": "rpk16", "name": "Kalashnikov RPK-16 5.45x39", "caliber": "5.45x39mm", "category": "Ametralladoras (LMG)",
        "base_ergo": 44, "base_recoil_v": 152, "base_recoil_h": 345, "base_weight_kg": 4.20, "base_velocity_ms": 910, "fire_rate": 650, "effective_dist_m": 650,
        "supported_slots": ["barrel", "muzzle", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
        "default_slots": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_dtk1", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ak_rk3", "stock": "stock_moe_pad", "optic": "optic_eotech_exps3", "magazine": "mag_ak_rpk_60", "tactical": "tac_an_peq15"},
        "presets": {"Killa 95-Drum": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_waffel", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_moe_pad", "optic": "optic_eotech_exps3", "magazine": "mag_ak_rpk_60", "tactical": "tac_an_peq15"}},
    }
}


def _register_full_eft_arsenal() -> None:
    """Registra el arsenal completo restante de Escape from Tarkov en MODDABLE_WEAPONS."""
    templates = {
        "ar_ak": {
            "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
            "default_slots": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_dtk1", "handguard": "hg_ak_b10m", "foregrip": "none", "pistol_grip": "pg_ak_std", "stock": "stock_ak_pt1", "optic": "optic_okp7", "magazine": "mag_ak_std_30", "tactical": "none"},
            "meta": {"barrel": "barrel_ak74_std", "muzzle": "muzzle_ak_waffel", "handguard": "hg_ak_b10m", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_ak_pt3", "optic": "optic_eotech_exps3", "magazine": "mag_ak_rpk_60", "tactical": "tac_an_peq15"},
        },
        "ar_nato": {
            "supported_slots": ["barrel", "muzzle", "handguard", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
            "default_slots": {"barrel": "barrel_m4_370mm", "muzzle": "muzzle_m4_birdcage", "handguard": "hg_m4_moe", "foregrip": "none", "pistol_grip": "pg_std_ar", "stock": "stock_colt_buff", "optic": "optic_eotech_exps3", "magazine": "mag_stanag_30", "tactical": "none"},
            "meta": {"barrel": "barrel_m4_406mm", "muzzle": "muzzle_m4_wave", "handguard": "hg_m4_mk16", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_vortex_razor", "magazine": "mag_pmag_d60", "tactical": "tac_an_peq15"},
        },
        "smg": {
            "supported_slots": ["muzzle", "foregrip", "stock", "optic", "magazine", "tactical"],
            "default_slots": {"muzzle": "none", "foregrip": "fg_magpul_rvg", "stock": "stock_vector_std", "optic": "optic_pk06", "magazine": "mag_vector_30", "tactical": "none"},
            "meta": {"muzzle": "muzzle_m4_wave", "foregrip": "fg_fortis_shift", "stock": "stock_vector_std", "optic": "optic_aimpoint_t1", "magazine": "mag_vector_30", "tactical": "tac_an_peq15"},
        },
        "dmr": {
            "supported_slots": ["barrel", "muzzle", "foregrip", "pistol_grip", "stock", "optic", "magazine", "tactical"],
            "default_slots": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "foregrip": "fg_magpul_rvg", "pistol_grip": "pg_ergo_deluxe", "stock": "stock_magpul_prs", "optic": "optic_valday", "magazine": "mag_sa58_20", "tactical": "none"},
            "meta": {"barrel": "barrel_sa58_21in", "muzzle": "muzzle_sa58_prs", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_gral_s", "stock": "stock_moe_pad", "optic": "optic_vortex_razor", "magazine": "mag_sa58_20", "tactical": "tac_an_peq15"},
        },
        "bolt": {
            "supported_slots": ["muzzle", "pistol_grip", "stock", "optic", "magazine", "tactical"],
            "default_slots": {"muzzle": "muzzle_sa58_prs", "pistol_grip": "pg_ergo_deluxe", "stock": "stock_dvl_folding", "optic": "optic_vortex_razor", "magazine": "mag_dvl_10", "tactical": "none"},
            "meta": {"muzzle": "muzzle_sa58_prs", "pistol_grip": "pg_gral_s", "stock": "stock_dvl_folding", "optic": "optic_schmidt_bender", "magazine": "mag_dvl_10", "tactical": "tac_an_peq15"},
        },
        "shotgun": {
            "supported_slots": ["barrel", "muzzle", "foregrip", "stock", "optic", "magazine", "tactical"],
            "default_slots": {"barrel": "barrel_mp133_510mm", "muzzle": "none", "foregrip": "none", "stock": "stock_mp133_std", "optic": "optic_pk06", "magazine": "mag_mp133_6", "tactical": "none"},
            "meta": {"barrel": "barrel_mp133_660mm", "muzzle": "muzzle_mp133_salvo", "foregrip": "fg_magpul_rvg", "stock": "stock_mp133_poly", "optic": "optic_aimpoint_t1", "magazine": "mag_mp133_8", "tactical": "tac_steiner_lastac"},
        },
        "lmg": {
            "supported_slots": ["muzzle", "foregrip", "pistol_grip", "stock", "optic", "tactical"],
            "default_slots": {"muzzle": "muzzle_ak_dtk1", "foregrip": "none", "pistol_grip": "pg_ak_std", "stock": "stock_ak_pt1", "optic": "optic_eotech_exps3", "tactical": "none"},
            "meta": {"muzzle": "muzzle_sa58_prs", "foregrip": "fg_fortis_shift", "pistol_grip": "pg_ak_rk3", "stock": "stock_moe_pad", "optic": "optic_valday", "tactical": "tac_an_peq15"},
        },
        "pistol": {
            "supported_slots": ["muzzle", "optic", "tactical"],
            "default_slots": {"muzzle": "none", "optic": "none", "tactical": "none"},
            "meta": {"muzzle": "muzzle_m4_thunderbeast", "optic": "optic_pk06", "tactical": "tac_steiner_lastac"},
        },
    }

    # (id, name, caliber, category, ergo, rec_v, rec_h, weight, vel, rpm, dist, tpl_key, img_key)
    arsenal = [
        # Rifles de Asalto adicionales
        ("ak74", "Kalashnikov AK-74 5.45x39", "5.45x39mm", "Rifles de Asalto", 45, 160, 365, 3.30, 910, 650, 600, "ar_ak", "ak_74n"),
        ("ak74m", "Kalashnikov AK-74M 5.45x39", "5.45x39mm", "Rifles de Asalto", 48, 152, 350, 3.40, 910, 650, 600, "ar_ak", "ak_74n"),
        ("aks74", "Kalashnikov AKS-74 5.45x39", "5.45x39mm", "Rifles de Asalto", 46, 162, 368, 3.20, 900, 650, 600, "ar_ak", "ak_74n"),
        ("aks74n", "Kalashnikov AKS-74N 5.45x39", "5.45x39mm", "Rifles de Asalto", 47, 159, 362, 3.25, 900, 650, 600, "ar_ak", "ak_74n"),
        ("aks74u", "Kalashnikov AKS-74U 5.45x39", "5.45x39mm", "Rifles de Asalto", 56, 182, 410, 2.70, 735, 650, 350, "ar_ak", "ak_74n"),
        ("aks74un", "Kalashnikov AKS-74UN 5.45x39", "5.45x39mm", "Rifles de Asalto", 56, 180, 405, 2.75, 735, 650, 350, "ar_ak", "ak_74n"),
        ("aks74ub", "Kalashnikov AKS-74UB 5.45x39", "5.45x39mm", "Rifles de Asalto", 57, 178, 400, 2.80, 735, 650, 350, "ar_ak", "ak_74n"),
        ("akmn", "Kalashnikov AKMN 7.62x39", "7.62x39mm", "Rifles de Asalto", 43, 192, 410, 3.35, 715, 600, 500, "ar_ak", "ak_74n"),
        ("akms", "Kalashnikov AKMS 7.62x39", "7.62x39mm", "Rifles de Asalto", 41, 198, 420, 3.30, 715, 600, 500, "ar_ak", "ak_74n"),
        ("akmsn", "Kalashnikov AKMSN 7.62x39", "7.62x39mm", "Rifles de Asalto", 42, 195, 415, 3.35, 715, 600, 500, "ar_ak", "ak_74n"),
        ("ak102", "Kalashnikov AK-102 5.56x45", "5.56x45mm NATO", "Rifles de Asalto", 53, 158, 365, 3.10, 850, 600, 500, "ar_ak", "ak_74n"),
        ("ak104", "Kalashnikov AK-104 7.62x39", "7.62x39mm", "Rifles de Asalto", 51, 192, 408, 3.10, 670, 600, 400, "ar_ak", "ak_74n"),
        ("ak105", "Kalashnikov AK-105 5.45x39", "5.45x39mm", "Rifles de Asalto", 52, 162, 370, 3.15, 840, 600, 500, "ar_ak", "ak_74n"),
        ("aug_a1", "Steyr AUG A1 5.56x45", "5.56x45mm NATO", "Rifles de Asalto", 60, 144, 345, 3.60, 910, 715, 500, "ar_nato", "m4a1"),
        ("aug_a3", "Steyr AUG A3 5.56x45", "5.56x45mm NATO", "Rifles de Asalto", 63, 138, 335, 3.45, 910, 715, 500, "ar_nato", "m4a1"),
        ("g36", "HK G36 5.56x45", "5.56x45mm NATO", "Rifles de Asalto", 56, 148, 355, 3.55, 895, 750, 500, "ar_nato", "m4a1"),
        ("ash12", "ASh-12 12.7x55", "12.7x55mm STs-130", "Rifles de Asalto", 42, 245, 480, 4.50, 310, 650, 250, "ar_nato", "gs_18"),
        # Carabinas adicionales
        ("sag_545", "SAG AK-545 5.45x39", "5.45x39mm", "Carabinas", 58, 134, 320, 3.30, 910, 40, 600, "ar_ak", "ak_74n"),
        ("sag_545_short", "SAG AK-545 Short 5.45x39", "5.45x39mm", "Carabinas", 64, 142, 335, 2.95, 840, 40, 450, "ar_ak", "ak_74n"),
        ("vpo136", "Molot VPO-136 Vepr-KM 7.62x39", "7.62x39mm", "Carabinas", 44, 190, 405, 3.35, 715, 40, 500, "ar_ak", "ak_74n"),
        ("vpo209", "Molot VPO-209 .366 TKM", ".366 TKM", "Carabinas", 46, 205, 430, 3.30, 600, 40, 300, "ar_ak", "ak_74n"),
        ("vpo101", "Molot VPO-101 Vepr Hunter 7.62x51", "7.62x51mm NATO", "Carabinas", 42, 198, 415, 3.90, 820, 40, 600, "dmr", "gs_24"),
        ("keltec_rfb", "Kel-Tec RFB 7.62x51", "7.62x51mm NATO", "Carabinas", 60, 178, 390, 3.70, 810, 40, 600, "dmr", "gs_18"),
        ("stm9", "Soyuz-TM STM-9 9x19", "9x19mm Parabellum", "Carabinas", 68, 92, 230, 2.65, 410, 40, 200, "smg", "gs_12"),
        ("saiga9", "Saiga-9 9x19", "9x19mm Parabellum", "Carabinas", 62, 104, 255, 2.95, 390, 40, 150, "smg", "gs_3"),
        # Subfusiles (SMG) adicionales
        ("mp7a1", "HK MP7A1 4.6x30", "4.6x30mm HK", "Subfusiles (SMG)", 70, 102, 250, 1.95, 720, 950, 200, "smg", "mp7a2"),
        ("vector9", "KRISS Vector 9x19", "9x19mm Parabellum", "Subfusiles (SMG)", 68, 86, 215, 2.60, 380, 950, 150, "smg", "gs_11"),
        ("ump45", "HK UMP 45 .45 ACP", ".45 ACP", "Subfusiles (SMG)", 64, 114, 275, 2.50, 285, 600, 150, "smg", "gs_5"),
        ("mp5k", "HK MP5K-N 9x19", "9x19mm Parabellum", "Subfusiles (SMG)", 76, 112, 270, 2.00, 375, 900, 100, "smg", "gs_5"),
        ("mp9", "B&T MP9 9x19", "9x19mm Parabellum", "Subfusiles (SMG)", 78, 96, 240, 1.40, 390, 900, 120, "smg", "gs_11"),
        ("mp9n", "B&T MP9-N 9x19", "9x19mm Parabellum", "Subfusiles (SMG)", 78, 94, 236, 1.42, 390, 1100, 120, "smg", "gs_11"),
        ("sr2m", "SR-2M Veresk 9x21", "9x21mm Gyurza", "Subfusiles (SMG)", 70, 106, 255, 1.65, 420, 950, 200, "smg", "mp7a2"),
        ("kedr", "PP-91 Kedr 9x18", "9x18mm PM", "Subfusiles (SMG)", 72, 102, 245, 1.54, 315, 900, 100, "smg", "gs_3"),
        ("kedrb", "PP-91-01 Kedr-B 9x18", "9x18mm PM", "Subfusiles (SMG)", 74, 96, 235, 1.75, 305, 900, 100, "smg", "gs_3"),
        ("klin", "PP-9 Klin 9x18", "9x18mm PM", "Subfusiles (SMG)", 72, 104, 248, 1.54, 325, 1000, 100, "smg", "gs_3"),
        ("ppsh41", "PPSh-41 7.62x25", "7.62x25mm TT", "Subfusiles (SMG)", 52, 118, 285, 3.63, 490, 1000, 150, "smg", "gs_3"),
        # DMR adicionales
        ("g28", "HK G28 7.62x51", "7.62x51mm NATO", "Rifles de Tirador (DMR)", 50, 165, 368, 4.40, 820, 700, 800, "dmr", "sr_25"),
        ("mk18", "SWORD Mk-18 Mjolnir .338 LM", ".338 Lapua Magnum", "Rifles de Tirador (DMR)", 36, 320, 560, 6.20, 920, 300, 1200, "dmr", "sr_25"),
        ("ak50", "TheAKGuy AK-50 .50 BMG", ".50 BMG (12.7x99)", "Rifles de Tirador (DMR)", 24, 390, 650, 11.50, 920, 180, 1500, "dmr", "sr_25"),
        # Rifles de Asalto / Carabinas / SMG recientes de EFT
        ("sr3m", "SR-3M 9x39", "9x39mm", "Rifles de Asalto", 64, 118, 280, 2.40, 310, 900, 350, "ar_ak", "vss_val"),
        ("9a91", "9A-91 9x39", "9x39mm", "Rifles de Asalto", 66, 125, 295, 2.10, 290, 700, 300, "ar_ak", "vss_val"),
        ("velociraptor", "Velociraptor .300 Blackout", ".300 Blackout", "Rifles de Asalto", 62, 138, 315, 2.95, 620, 800, 450, "ar_nato", "m4a1"),
        ("vsk94", "VSK-94 9x39", "9x39mm", "Rifles de Tirador (DMR)", 58, 120, 285, 2.80, 295, 700, 400, "dmr", "vss_val"),
        ("svt40", "SVT-40 7.62x54R", "7.62x54mm R", "Carabinas", 34, 210, 420, 3.85, 830, 350, 800, "dmr", "gs_21"),
        ("avt40", "AVT-40 7.62x54R", "7.62x54mm R", "Carabinas", 32, 225, 445, 3.90, 830, 750, 800, "dmr", "gs_21"),
        ("uzi", "IWI UZI 9x19", "9x19mm Parabellum", "Subfusiles (SMG)", 68, 92, 230, 3.50, 400, 600, 200, "smg", "gs_5"),
        ("uzi_pro", "IWI UZI PRO Pistol 9x19", "9x19mm Parabellum", "Subfusiles (SMG)", 76, 86, 215, 1.90, 380, 1050, 150, "smg", "gs_5"),
        # Francotiradores (Bolt-Action) adicionales
        ("sv98", "SV-98 7.62x54R", "7.62x54mm R", "Francotirador (Bolt)", 38, 230, 460, 4.80, 850, 30, 1000, "bolt", "dvl_10"),
        ("t5000", "ORSIS T-5000M 7.62x51", "7.62x51mm NATO", "Francotirador (Bolt)", 46, 215, 440, 5.20, 860, 30, 1100, "bolt", "dvl_10"),
        ("mosin_sniper", "Mosin 7.62x54R (Sniper)", "7.62x54mm R", "Francotirador (Bolt)", 30, 245, 480, 4.20, 865, 30, 1000, "bolt", "dvl_10"),
        ("mosin_inf", "Mosin 7.62x54R (Infantry)", "7.62x54mm R", "Francotirador (Bolt)", 34, 240, 470, 4.00, 865, 30, 800, "bolt", "dvl_10"),
        ("vpo215", "Molot VPO-215 Gornostay .366", ".366 TKM", "Francotirador (Bolt)", 48, 210, 430, 3.00, 610, 30, 400, "bolt", "dvl_10"),
        # Escopetas adicionales
        ("mp153", "MP-153 12/76", "12/76 Gauge", "Escopetas", 46, 275, 450, 3.50, 420, 40, 80, "shotgun", "gs_1"),
        ("mp155", "MP-155 12/76", "12/76 Gauge", "Escopetas", 52, 270, 440, 3.30, 420, 40, 80, "shotgun", "gs_1"),
        ("m870", "Remington Model 870 12/76", "12/76 Gauge", "Escopetas", 48, 285, 465, 3.40, 415, 30, 70, "shotgun", "gs_1"),
        ("m590a1", "Mossberg 590A1 12/76", "12/76 Gauge", "Escopetas", 50, 280, 460, 3.30, 415, 30, 70, "shotgun", "gs_1"),
        ("benelli_m3", "Benelli M3 Super 90 12/76", "12/76 Gauge", "Escopetas", 54, 268, 435, 3.35, 420, 40, 80, "shotgun", "gs_1"),
        ("ks23m", "TOZ KS-23M 23x75", "23x75mm R", "Escopetas", 42, 340, 560, 3.85, 390, 30, 50, "shotgun", "gs_1"),
        ("toz106", "TOZ-106 20/70", "20/70 Gauge", "Escopetas", 56, 230, 390, 2.50, 370, 30, 50, "shotgun", "gs_1"),
        # Ametralladoras (LMG) adicionales
        ("pkm", "Kalashnikov PKM 7.62x54R", "7.62x54mm R", "Ametralladoras (LMG)", 28, 195, 430, 7.50, 825, 650, 1000, "lmg", "ak_74n"),
        ("pkp", "Kalashnikov PKP Pecheneg 7.62x54R", "7.62x54mm R", "Ametralladoras (LMG)", 30, 190, 420, 8.20, 825, 650, 1000, "lmg", "ak_74n"),
        ("rpd", "Degtyarev RPD 7.62x39", "7.62x39mm", "Ametralladoras (LMG)", 34, 175, 385, 7.40, 735, 650, 800, "lmg", "ak_74n"),
        ("m60e4", "US Ordnance M60E4 7.62x51", "7.62x51mm NATO", "Ametralladoras (LMG)", 32, 185, 410, 9.60, 853, 550, 1000, "lmg", "gs_18"),
        # Pistolas y Revólveres
        ("five_seven", "FN Five-seveN Mk2 5.7x28", "5.7x28mm FN", "Pistolas", 86, 130, 260, 0.62, 650, 40, 100, "pistol", "gs_10"),
        ("deagle_l5", "Desert Eagle L5 .50 AE", ".50 AE", "Pistolas", 74, 240, 410, 1.45, 470, 40, 100, "pistol", "gs_10"),
        ("deagle_xix", "Desert Eagle Mk XIX .50 AE", ".50 AE", "Pistolas", 70, 255, 430, 1.99, 470, 40, 100, "pistol", "gs_10"),
        ("glock17", "Glock 17 9x19", "9x19mm Parabellum", "Pistolas", 84, 120, 245, 0.71, 375, 40, 75, "pistol", "gs_10"),
        ("glock18c", "Glock 18C 9x19", "9x19mm Parabellum", "Pistolas", 82, 125, 255, 0.72, 375, 1200, 75, "pistol", "gs_10"),
        ("p226r", "SIG P226R 9x19", "9x19mm Parabellum", "Pistolas", 82, 122, 248, 0.96, 380, 40, 75, "pistol", "gs_10"),
        ("sr1mp", "SR-1MP Gyurza 9x21", "9x21mm Gyurza", "Pistolas", 82, 136, 270, 0.89, 420, 40, 100, "pistol", "gs_10"),
        ("usp45", "HK USP .45 ACP", ".45 ACP", "Pistolas", 80, 145, 285, 0.85, 285, 40, 75, "pistol", "gs_10"),
        ("m9a3", "Beretta M9A3 9x19", "9x19mm Parabellum", "Pistolas", 84, 124, 250, 0.94, 380, 40, 75, "pistol", "gs_10"),
        ("rsh12", "RSh-12 12.7x55", "12.7x55mm STs-130", "Pistolas", 68, 280, 470, 2.20, 300, 40, 100, "pistol", "gs_10"),
    ]

    for w_id, name, cal, cat, ergo, rv, rh, wt, vel, rpm, dist, tpl_key, img_key in arsenal:
        if w_id in MODDABLE_WEAPONS:
            continue
        tpl = templates[tpl_key]
        MODDABLE_WEAPONS[w_id] = {
            "id": w_id,
            "name": name,
            "caliber": cal,
            "category": cat,
            "img_key": img_key,
            "base_ergo": ergo,
            "base_recoil_v": rv,
            "base_recoil_h": rh,
            "base_weight_kg": wt,
            "base_velocity_ms": vel,
            "fire_rate": rpm,
            "effective_dist_m": dist,
            "supported_slots": list(tpl["supported_slots"]),
            "default_slots": dict(tpl["default_slots"]),
            "presets": {"Meta Build": dict(tpl["meta"])},
        }


_register_full_eft_arsenal()

# Catálogo completo de accesorios compatibles con deltas balísticos y disponibilidad en Traders
ATTACHMENTS_CATALOG: Dict[str, Dict[str, Any]] = {
    "none": {
        "id": "none",
        "name": "— Ninguno / Desmontado —",
        "category": "none",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.0,
        "velocity_delta_pct": 0.0,
        "trader": "—",
        "loyalty_level": 1,
        "price_rubles": 0
    },

    # --- CAÑONES (BARRELS) ---
    "barrel_m4_260mm": {
        "id": "barrel_m4_260mm",
        "name": "Cañón 260mm para M4A1 (10.25\")",
        "category": "barrel",
        "ergo_delta": 4.0,
        "recoil_pct_delta": 8.0,
        "weight_delta_kg": -0.22,
        "velocity_delta_pct": -4.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 14200
    },
    "barrel_m4_370mm": {
        "id": "barrel_m4_370mm",
        "name": "Cañón 370mm estándar para M4A1 (14.5\")",
        "category": "barrel",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.0,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 18500
    },
    "barrel_m4_406mm": {
        "id": "barrel_m4_406mm",
        "name": "Cañón 406mm Daniel Defense para M4A1 (16\")",
        "category": "barrel",
        "ergo_delta": -4.0,
        "recoil_pct_delta": -5.0,
        "weight_delta_kg": 0.22,
        "velocity_delta_pct": 2.5,
        "trader": "Peacekeeper",
        "loyalty_level": 3,
        "price_rubles": 24800
    },
    "barrel_ak74_std": {
        "id": "barrel_ak74_std",
        "name": "Cañón 415mm estándar para AK-74",
        "category": "barrel",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.0,
        "velocity_delta_pct": 0.0,
        "trader": "Prapor",
        "loyalty_level": 1,
        "price_rubles": 8500
    },
    "barrel_spear_13in": {
        "id": "barrel_spear_13in",
        "name": "Cañón 13\" de precisión SIG SPEAR",
        "category": "barrel",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.0,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 35000
    },
    "barrel_sa58_11in": {
        "id": "barrel_sa58_11in",
        "name": "Cañón corto 11\" SA-58 OSW",
        "category": "barrel",
        "ergo_delta": 5.0,
        "recoil_pct_delta": 14.0,
        "weight_delta_kg": -0.42,
        "velocity_delta_pct": -6.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 22000
    },
    "barrel_sa58_21in": {
        "id": "barrel_sa58_21in",
        "name": "Cañón pesado 21\" SA-58 Heavy Match",
        "category": "barrel",
        "ergo_delta": -10.0,
        "recoil_pct_delta": -12.0,
        "weight_delta_kg": 0.65,
        "velocity_delta_pct": 5.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 38000
    },
    "barrel_mp133_510mm": {
        "id": "barrel_mp133_510mm",
        "name": "Cañón 510mm con cinta ventilada MP-133",
        "category": "barrel",
        "ergo_delta": -2.0,
        "recoil_pct_delta": -3.0,
        "weight_delta_kg": 0.15,
        "velocity_delta_pct": 1.5,
        "trader": "Jaeger",
        "loyalty_level": 1,
        "price_rubles": 11500
    },
    "barrel_mp133_660mm": {
        "id": "barrel_mp133_660mm",
        "name": "Cañón largo 660mm MP-133 cazador",
        "category": "barrel",
        "ergo_delta": -6.0,
        "recoil_pct_delta": -7.0,
        "weight_delta_kg": 0.38,
        "velocity_delta_pct": 4.0,
        "trader": "Jaeger",
        "loyalty_level": 2,
        "price_rubles": 16000
    },
    "barrel_vector_std": {
        "id": "barrel_vector_std",
        "name": "Cañón estándar KRISS Vector .45",
        "category": "barrel",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.0,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 18000
    },
    "barrel_dvl_integral": {
        "id": "barrel_dvl_integral",
        "name": "Cañón integrado con silenciador sónico DVL-10",
        "category": "barrel",
        "ergo_delta": 0.0,
        "recoil_pct_delta": -8.0,
        "weight_delta_kg": 0.0,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 4,
        "price_rubles": 98000
    },
    "barrel_mk47_406mm": {
        "id": "barrel_mk47_406mm",
        "name": "Cañón 406mm Mk47 16\" Banshee",
        "category": "barrel",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.0,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 28000
    },

    # --- BOCACHAS Y SILENCIADORES (MUZZLE) ---
    "muzzle_m4_birdcage": {
        "id": "muzzle_m4_birdcage",
        "name": "Bocacha apagallamas A2 Flash Hider",
        "category": "muzzle",
        "ergo_delta": 1.0,
        "recoil_pct_delta": -3.0,
        "weight_delta_kg": 0.06,
        "velocity_delta_pct": 0.5,
        "trader": "Peacekeeper",
        "loyalty_level": 1,
        "price_rubles": 1900
    },
    "muzzle_m4_kac_qdss": {
        "id": "muzzle_m4_kac_qdss",
        "name": "Silenciador KAC QDSS NT-4 5.56 (FDE/Negro)",
        "category": "muzzle",
        "ergo_delta": -8.0,
        "recoil_pct_delta": -11.0,
        "weight_delta_kg": 0.52,
        "velocity_delta_pct": 1.5,
        "trader": "Peacekeeper",
        "loyalty_level": 3,
        "price_rubles": 48200
    },
    "muzzle_m4_thunderbeast": {
        "id": "muzzle_m4_thunderbeast",
        "name": "Silenciador Thunder Beast Ultra 5",
        "category": "muzzle",
        "ergo_delta": -5.0,
        "recoil_pct_delta": -9.0,
        "weight_delta_kg": 0.32,
        "velocity_delta_pct": 1.2,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 52000
    },
    "muzzle_m4_wave": {
        "id": "muzzle_m4_wave",
        "name": "Silenciador Daniel Defense Wave QD 5.56",
        "category": "muzzle",
        "ergo_delta": -7.0,
        "recoil_pct_delta": -12.0,
        "weight_delta_kg": 0.48,
        "velocity_delta_pct": 2.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 64000
    },
    "muzzle_ak_dtk1": {
        "id": "muzzle_ak_dtk1",
        "name": "Freno de boca compensador Zenit DTK-1 7.62/5.45",
        "category": "muzzle",
        "ergo_delta": 1.0,
        "recoil_pct_delta": -9.0,
        "weight_delta_kg": 0.12,
        "velocity_delta_pct": 0.5,
        "trader": "Prapor",
        "loyalty_level": 2,
        "price_rubles": 8500
    },
    "muzzle_ak_rotor43": {
        "id": "muzzle_ak_rotor43",
        "name": "Silenciador Rotor 43 5.45x39",
        "category": "muzzle",
        "ergo_delta": -9.0,
        "recoil_pct_delta": -8.0,
        "weight_delta_kg": 0.49,
        "velocity_delta_pct": 1.0,
        "trader": "Prapor",
        "loyalty_level": 2,
        "price_rubles": 32000
    },
    "muzzle_ak_waffel": {
        "id": "muzzle_ak_waffel",
        "name": "Silenciador KAC Waffel Silencer 5.45",
        "category": "muzzle",
        "ergo_delta": -11.0,
        "recoil_pct_delta": -15.0,
        "weight_delta_kg": 0.62,
        "velocity_delta_pct": 2.2,
        "trader": "Skier",
        "loyalty_level": 4,
        "price_rubles": 95000
    },
    "muzzle_spear_slx": {
        "id": "muzzle_spear_slx",
        "name": "Silenciador SIG SLX 6.8x51 QD",
        "category": "muzzle",
        "ergo_delta": -7.0,
        "recoil_pct_delta": -12.0,
        "weight_delta_kg": 0.54,
        "velocity_delta_pct": 2.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 75000
    },
    "muzzle_sa58_prs": {
        "id": "muzzle_sa58_prs",
        "name": "Freno Lantac Dragon 7.62 + Silenciador PRS QDC",
        "category": "muzzle",
        "ergo_delta": -6.0,
        "recoil_pct_delta": -16.0,
        "weight_delta_kg": 0.58,
        "velocity_delta_pct": 2.5,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 56000
    },
    "muzzle_mp133_gk02": {
        "id": "muzzle_mp133_gk02",
        "name": "Compensador de retroceso ME Cylinder + GK-02 12ga",
        "category": "muzzle",
        "ergo_delta": -2.0,
        "recoil_pct_delta": -11.0,
        "weight_delta_kg": 0.24,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 2,
        "price_rubles": 14000
    },
    "muzzle_mp133_salvo": {
        "id": "muzzle_mp133_salvo",
        "name": "Silenciador SilencerCo Salvo 12 (12 gauge)",
        "category": "muzzle",
        "ergo_delta": -12.0,
        "recoil_pct_delta": -14.0,
        "weight_delta_kg": 0.92,
        "velocity_delta_pct": 1.5,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 48000
    },
    "muzzle_vector_silencer": {
        "id": "muzzle_vector_silencer",
        "name": "Silenciador SilencerCo Osprey .45 ACP",
        "category": "muzzle",
        "ergo_delta": -5.0,
        "recoil_pct_delta": -10.0,
        "weight_delta_kg": 0.31,
        "velocity_delta_pct": 1.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 34000
    },
    "muzzle_mk47_brake": {
        "id": "muzzle_mk47_brake",
        "name": "Freno de boca CMMG SV Brake 7.62",
        "category": "muzzle",
        "ergo_delta": 2.0,
        "recoil_pct_delta": -8.0,
        "weight_delta_kg": 0.10,
        "velocity_delta_pct": 0.5,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 12000
    },

    # --- GUARDAMANOS (HANDGUARDS) ---
    "hg_m4_moe": {
        "id": "hg_m4_moe",
        "name": "Guardamanos Magpul MOE SL Carbine M4",
        "category": "handguard",
        "ergo_delta": 6.0,
        "recoil_pct_delta": -1.0,
        "weight_delta_kg": 0.18,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 1,
        "price_rubles": 8500
    },
    "hg_m4_ris2": {
        "id": "hg_m4_ris2",
        "name": "Guardamanos Daniel Defense RIS II 9.5 (FDE)",
        "category": "handguard",
        "ergo_delta": 5.0,
        "recoil_pct_delta": -3.0,
        "weight_delta_kg": 0.38,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 31000
    },
    "hg_m4_mk16": {
        "id": "hg_m4_mk16",
        "name": "Guardamanos Geissele SMR MK16 9.5 DDC",
        "category": "handguard",
        "ergo_delta": 8.0,
        "recoil_pct_delta": -3.0,
        "weight_delta_kg": 0.29,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 35000
    },
    "hg_ak_b10m": {
        "id": "hg_ak_b10m",
        "name": "Guardamanos Zenit B-10M con montura B-19",
        "category": "handguard",
        "ergo_delta": 5.0,
        "recoil_pct_delta": -2.0,
        "weight_delta_kg": 0.22,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 14500
    },
    "hg_ak_b30": {
        "id": "hg_ak_b30",
        "name": "Guardamanos extendido Zenit B-30 con B-31S",
        "category": "handguard",
        "ergo_delta": 7.0,
        "recoil_pct_delta": -4.0,
        "weight_delta_kg": 0.35,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 26000
    },
    "hg_spear_std": {
        "id": "hg_spear_std",
        "name": "Guardamanos M-LOK oficial SIG SPEAR",
        "category": "handguard",
        "ergo_delta": 6.0,
        "recoil_pct_delta": -2.0,
        "weight_delta_kg": 0.30,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 29000
    },
    "hg_sa58_quad": {
        "id": "hg_sa58_quad",
        "name": "Guardamanos DS Arms SA-58 Quad Rail",
        "category": "handguard",
        "ergo_delta": 4.0,
        "recoil_pct_delta": -3.0,
        "weight_delta_kg": 0.40,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 19000
    },
    "hg_mp133_cust": {
        "id": "hg_mp133_cust",
        "name": "Guardamanos de plástico con rieles tácticos MP-133",
        "category": "handguard",
        "ergo_delta": 4.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.16,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 1,
        "price_rubles": 7200
    },
    "hg_mk47_std": {
        "id": "hg_mk47_std",
        "name": "Guardamanos CMMG EML15 M-LOK 15\"",
        "category": "handguard",
        "ergo_delta": 7.0,
        "recoil_pct_delta": -2.5,
        "weight_delta_kg": 0.32,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 22000
    },

    # --- EMPUÑADURAS FRONTALES (FOREGRIPS) ---
    "fg_magpul_rvg": {
        "id": "fg_magpul_rvg",
        "name": "Empuñadura Magpul RVG Vertical",
        "category": "foregrip",
        "ergo_delta": 7.0,
        "recoil_pct_delta": -1.5,
        "weight_delta_kg": 0.08,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 9500
    },
    "fg_fortis_shift": {
        "id": "fg_fortis_shift",
        "name": "Empuñadura esqueleto Fortis Shift Tactical",
        "category": "foregrip",
        "ergo_delta": 9.0,
        "recoil_pct_delta": -1.5,
        "weight_delta_kg": 0.06,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 24000
    },
    "fg_bcm_gunfighter": {
        "id": "fg_bcm_gunfighter",
        "name": "Empuñadura BCM Gunfighter Mod 3",
        "category": "foregrip",
        "ergo_delta": 7.0,
        "recoil_pct_delta": -2.0,
        "weight_delta_kg": 0.07,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 13000
    },
    "fg_se5_express": {
        "id": "fg_se5_express",
        "name": "Empuñadura táctica Stark SE-5 Express",
        "category": "foregrip",
        "ergo_delta": 8.0,
        "recoil_pct_delta": -2.0,
        "weight_delta_kg": 0.08,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 28000
    },
    "fg_zenit_rk2": {
        "id": "fg_zenit_rk2",
        "name": "Empuñadura pesada Zenit RK-2 (Máximo Control)",
        "category": "foregrip",
        "ergo_delta": 2.0,
        "recoil_pct_delta": -5.0,
        "weight_delta_kg": 0.18,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 4,
        "price_rubles": 38000
    },

    # --- PISTOLETES (PISTOL GRIPS) ---
    "pg_std_ar": {
        "id": "pg_std_ar",
        "name": "Pistolete estándar Colt A2 AR-15",
        "category": "pistol_grip",
        "ergo_delta": 3.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.09,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 1,
        "price_rubles": 1200
    },
    "pg_magpul_moe_ar": {
        "id": "pg_magpul_moe_ar",
        "name": "Pistolete Magpul MOE AR-15",
        "category": "pistol_grip",
        "ergo_delta": 7.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.08,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 7500
    },
    "pg_ergo_deluxe": {
        "id": "pg_ergo_deluxe",
        "name": "Pistolete ergonómico Ergo Deluxe Tactical",
        "category": "pistol_grip",
        "ergo_delta": 13.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.11,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 19500
    },
    "pg_gral_s": {
        "id": "pg_gral_s",
        "name": "Pistolete de aluminio Naroh Arms GRAL-S",
        "category": "pistol_grip",
        "ergo_delta": 15.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.12,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 3,
        "price_rubles": 24000
    },
    "pg_stark_ar": {
        "id": "pg_stark_ar",
        "name": "Pistolete Stark AR Rifle Grip con gancho",
        "category": "pistol_grip",
        "ergo_delta": 9.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.09,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 12000
    },
    "pg_ak_std": {
        "id": "pg_ak_std",
        "name": "Pistolete de baquelita original AK",
        "category": "pistol_grip",
        "ergo_delta": 4.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.07,
        "velocity_delta_pct": 0.0,
        "trader": "Prapor",
        "loyalty_level": 1,
        "price_rubles": 1100
    },
    "pg_ak_rk3": {
        "id": "pg_ak_rk3",
        "name": "Pistolete táctico Zenit RK-3 AK",
        "category": "pistol_grip",
        "ergo_delta": 12.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.11,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 14000
    },
    "pg_mp133_pistol": {
        "id": "pg_mp133_pistol",
        "name": "Pistolete sintético recortado MP-133",
        "category": "pistol_grip",
        "ergo_delta": 8.0,
        "recoil_pct_delta": 8.0,
        "weight_delta_kg": -0.35,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 1,
        "price_rubles": 5500
    },

    # --- CULATAS (STOCKS) ---
    "stock_colt_buff": {
        "id": "stock_colt_buff",
        "name": "Tubo Colt Buffer + Culata estándar M4SS",
        "category": "stock",
        "ergo_delta": 2.0,
        "recoil_pct_delta": -22.0,
        "weight_delta_kg": 0.32,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 1,
        "price_rubles": 8000
    },
    "stock_magpul_ctr": {
        "id": "stock_magpul_ctr",
        "name": "Culata Magpul CTR Carbine + Buffer Tube",
        "category": "stock",
        "ergo_delta": 5.0,
        "recoil_pct_delta": -34.0,
        "weight_delta_kg": 0.36,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 19000
    },
    "stock_sopmod": {
        "id": "stock_sopmod",
        "name": "Culata B5 Systems SOPMOD Stock",
        "category": "stock",
        "ergo_delta": 4.0,
        "recoil_pct_delta": -35.0,
        "weight_delta_kg": 0.39,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 21000
    },
    "stock_moe_pad": {
        "id": "stock_moe_pad",
        "name": "Culata Magpul MOE Carbine + Cantonera Rubber Pad",
        "category": "stock",
        "ergo_delta": 6.0,
        "recoil_pct_delta": -36.0,
        "weight_delta_kg": 0.40,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 26000
    },
    "stock_magpul_prs": {
        "id": "stock_magpul_prs",
        "name": "Culata de precisión pesada Magpul PRS GEN3",
        "category": "stock",
        "ergo_delta": -2.0,
        "recoil_pct_delta": -39.0,
        "weight_delta_kg": 0.78,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 4,
        "price_rubles": 45000
    },
    "stock_ak_pt1": {
        "id": "stock_ak_pt1",
        "name": "Culata plegable Zenit PT-1 \"Klassika\" con pad",
        "category": "stock",
        "ergo_delta": 5.0,
        "recoil_pct_delta": -35.0,
        "weight_delta_kg": 0.45,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 22000
    },
    "stock_ak_pt3": {
        "id": "stock_ak_pt3",
        "name": "Culata plegable táctica Zenit PT-3 \"Klassika\"",
        "category": "stock",
        "ergo_delta": 6.0,
        "recoil_pct_delta": -38.0,
        "weight_delta_kg": 0.52,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 34000
    },
    "stock_mp133_std": {
        "id": "stock_mp133_std",
        "name": "Culata fija de madera original MP-133",
        "category": "stock",
        "ergo_delta": 0.0,
        "recoil_pct_delta": -28.0,
        "weight_delta_kg": 0.45,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 1,
        "price_rubles": 4000
    },
    "stock_mp133_poly": {
        "id": "stock_mp133_poly",
        "name": "Culata de polímero con cantonera amortiguadora",
        "category": "stock",
        "ergo_delta": 4.0,
        "recoil_pct_delta": -32.0,
        "weight_delta_kg": 0.38,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 2,
        "price_rubles": 9500
    },
    "stock_vector_std": {
        "id": "stock_vector_std",
        "name": "Culata plegable original KRISS Vector",
        "category": "stock",
        "ergo_delta": 4.0,
        "recoil_pct_delta": -26.0,
        "weight_delta_kg": 0.28,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 14000
    },
    "stock_dvl_folding": {
        "id": "stock_dvl_folding",
        "name": "Chasis y culata táctica esquelética DVL-10",
        "category": "stock",
        "ergo_delta": 2.0,
        "recoil_pct_delta": -30.0,
        "weight_delta_kg": 0.60,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 4,
        "price_rubles": 42000
    },

    # --- MIRAS Y ÓPTICAS (OPTICS) ---
    "optic_eotech_exps3": {
        "id": "optic_eotech_exps3",
        "name": "Mira Holográfica EOTech EXPS3-0 (Retícula Circular)",
        "category": "optic",
        "ergo_delta": 2.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.25,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 29000
    },
    "optic_vortex_razor": {
        "id": "optic_vortex_razor",
        "name": "Mira Variable Vortex Razor HD Gen II 1-6x24 con montura 30mm",
        "category": "optic",
        "ergo_delta": -4.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.68,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 85000
    },
    "optic_aimpoint_t1": {
        "id": "optic_aimpoint_t1",
        "name": "Punto Rojo Compacto Aimpoint Micro T-1",
        "category": "optic",
        "ergo_delta": 4.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.11,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 18000
    },
    "optic_pk06": {
        "id": "optic_pk06",
        "name": "Colimador compacto BelOMO PK-06",
        "category": "optic",
        "ergo_delta": 3.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.09,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 1,
        "price_rubles": 16000
    },
    "optic_okp7": {
        "id": "optic_okp7",
        "name": "Colimador de bajo perfil OKP-7 (Dovetail/Riel)",
        "category": "optic",
        "ergo_delta": 2.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.18,
        "velocity_delta_pct": 0.0,
        "trader": "Prapor",
        "loyalty_level": 2,
        "price_rubles": 17500
    },
    "optic_valday": {
        "id": "optic_valday",
        "name": "Mira Prismática Dual Valday PS-320 1x/6x",
        "category": "optic",
        "ergo_delta": -3.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.48,
        "velocity_delta_pct": 0.0,
        "trader": "Prapor",
        "loyalty_level": 3,
        "price_rubles": 42000
    },
    "optic_schmidt_bender": {
        "id": "optic_schmidt_bender",
        "name": "Telescopio de Francotirador Schmidt & Bender PM II 1-8x24",
        "category": "optic",
        "ergo_delta": -6.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.77,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 3,
        "price_rubles": 92000
    },

    # --- CARGADORES (MAGAZINES) ---
    "mag_stanag_30": {
        "id": "mag_stanag_30",
        "name": "Cargador metálico Colt STANAG 30 cartuchos 5.56",
        "category": "magazine",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.11,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 1,
        "price_rubles": 2800
    },
    "mag_pmag_30": {
        "id": "mag_pmag_30",
        "name": "Cargador Magpul PMAG 30 GEN M3 con ventana 5.56",
        "category": "magazine",
        "ergo_delta": 1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.14,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 8200
    },
    "mag_pmag_d60": {
        "id": "mag_pmag_d60",
        "name": "Tambor Magpul PMAG D-60 60 cartuchos 5.56x45",
        "category": "magazine",
        "ergo_delta": -10.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.58,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 4,
        "price_rubles": 58000
    },
    "mag_ak_std_30": {
        "id": "mag_ak_std_30",
        "name": "Cargador de polímero AK-74 30 cartuchos 5.45",
        "category": "magazine",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.19,
        "velocity_delta_pct": 0.0,
        "trader": "Prapor",
        "loyalty_level": 1,
        "price_rubles": 2200
    },
    "mag_ak_rpk_60": {
        "id": "mag_ak_rpk_60",
        "name": "Tambor de alta capacidad RPK-16 60 cartuchos 5.45",
        "category": "magazine",
        "ergo_delta": -9.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.55,
        "velocity_delta_pct": 0.0,
        "trader": "Prapor",
        "loyalty_level": 3,
        "price_rubles": 42000
    },
    "mag_spear_20": {
        "id": "mag_spear_20",
        "name": "Cargador metálico SIG Lancer 20 cartuchos 6.8x51",
        "category": "magazine",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.18,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 3,
        "price_rubles": 12000
    },
    "mag_spear_25": {
        "id": "mag_spear_25",
        "name": "Cargador extendido SIG 25 cartuchos 6.8x51",
        "category": "magazine",
        "ergo_delta": -3.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.24,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 18000
    },
    "mag_sa58_20": {
        "id": "mag_sa58_20",
        "name": "Cargador metálico estándar SA-58 20 cartuchos 7.62",
        "category": "magazine",
        "ergo_delta": -2.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.22,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 6500
    },
    "mag_sa58_30": {
        "id": "mag_sa58_30",
        "name": "Cargador curvo extendido SA-58 30 cartuchos 7.62",
        "category": "magazine",
        "ergo_delta": -5.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.35,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 19000
    },
    "mag_mp133_6": {
        "id": "mag_mp133_6",
        "name": "Tubo depósito de 6 cartuchos MP-133 12ga",
        "category": "magazine",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.12,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 1,
        "price_rubles": 4500
    },
    "mag_mp133_8": {
        "id": "mag_mp133_8",
        "name": "Tubo depósito extendido de 8 cartuchos MP-133 12ga",
        "category": "magazine",
        "ergo_delta": -3.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.21,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 2,
        "price_rubles": 7800
    },
    "mag_vector_30": {
        "id": "mag_vector_30",
        "name": "Cargador extendido Glock .45 ACP 30 cartuchos",
        "category": "magazine",
        "ergo_delta": -2.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.16,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 9200
    },
    "mag_dvl_10": {
        "id": "mag_dvl_10",
        "name": "Cargador monohilera DVL-10 10 cartuchos 7.62x51",
        "category": "magazine",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.15,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 4,
        "price_rubles": 14000
    },

    # --- DISPOSITIVOS TÁCTICOS (TACTICAL) ---
    "tac_steiner_lastac": {
        "id": "tac_steiner_lastac",
        "name": "Láser táctico Steiner LAS/TAC 2 (Láser Rojo)",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.09,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 12500
    },
    "tac_an_peq15": {
        "id": "tac_an_peq15",
        "name": "Designador Láser e Iluminador IR AN/PEQ-15",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.15,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 3,
        "price_rubles": 26000
    },
    "tac_holosun_ls321": {
        "id": "tac_holosun_ls321",
        "name": "Módulo táctico Holosun LS321 (Láser Verde / IR)",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.14,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 24000
    },
    # --- DISPOSITIVOS TÁCTICOS ADICIONALES (LÁSERES / LINTERNAS) ---
    "tac_ncstar_blue": {
        "id": "tac_ncstar_blue",
        "name": "Láser táctico NcSTAR Tactical Blue Laser",
        "category": "tactical",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.06,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 1,
        "price_rubles": 6500
    },
    "tac_zenit_perst3": {
        "id": "tac_zenit_perst3",
        "name": "Designador táctico Zenit Perst-3 (Láser Rojo/Verde/IR)",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.21,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 29500
    },
    "tac_steiner_dbal_pl": {
        "id": "tac_steiner_dbal_pl",
        "name": "Módulo táctico Steiner DBAL-PL (Linterna + Láser/IR)",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.15,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 22000
    },
    "tac_surefire_x400": {
        "id": "tac_surefire_x400",
        "name": "Linterna táctica + Láser SureFire X400 Ultra",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.14,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 18500
    },
    "tac_olight_baldr_pro": {
        "id": "tac_olight_baldr_pro",
        "name": "Linterna táctica + Láser Olight Baldr Pro",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.13,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 15000
    },
    "tac_zenit_klesch2p": {
        "id": "tac_zenit_klesch2p",
        "name": "Linterna + Láser Zenit Klesch-2P",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.16,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 16500
    },
    "tac_zenit_klesch2u": {
        "id": "tac_zenit_klesch2u",
        "name": "Linterna táctica Zenit Klesch-2U",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.15,
        "velocity_delta_pct": 0.0,
        "trader": "Prapor",
        "loyalty_level": 2,
        "price_rubles": 13500
    },
    "tac_surefire_xc1": {
        "id": "tac_surefire_xc1",
        "name": "Linterna compacta SureFire XC1",
        "category": "tactical",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.05,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 11500
    },
    "tac_mawl_c1": {
        "id": "tac_mawl_c1",
        "name": "Designador Láser B.E. Meyers MAWL-C1+",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.29,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 46000
    },
    "tac_la5b_peq": {
        "id": "tac_la5b_peq",
        "name": "Designador táctico L3Harris LA-5B/PEQ",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.21,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 38000
    },
    "tac_ultrafire_501b": {
        "id": "tac_ultrafire_501b",
        "name": "Linterna táctica UltraFire WF-501B",
        "category": "tactical",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.12,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 1,
        "price_rubles": 7800
    },
    # --- EMPUÑADURAS FRONTALES ADICIONALES ---
    "fg_zenit_rk1": {
        "id": "fg_zenit_rk1",
        "name": "Empuñadura Zenit RK-1",
        "category": "foregrip",
        "ergo_delta": 1.0,
        "recoil_pct_delta": -3.0,
        "weight_delta_kg": 0.14,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 24000
    },
    "fg_zenit_rk1_b25u": {
        "id": "fg_zenit_rk1_b25u",
        "name": "Empuñadura Zenit RK-1 en montura B-25U",
        "category": "foregrip",
        "ergo_delta": 4.0,
        "recoil_pct_delta": -3.0,
        "weight_delta_kg": 0.18,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 4,
        "price_rubles": 42000
    },
    "fg_zenit_rk0": {
        "id": "fg_zenit_rk0",
        "name": "Empuñadura Zenit RK-0",
        "category": "foregrip",
        "ergo_delta": 3.0,
        "recoil_pct_delta": -2.0,
        "weight_delta_kg": 0.11,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 14500
    },
    "fg_magpul_afg": {
        "id": "fg_magpul_afg",
        "name": "Empuñadura angular Magpul AFG (Negra)",
        "category": "foregrip",
        "ergo_delta": 5.0,
        "recoil_pct_delta": -1.5,
        "weight_delta_kg": 0.08,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 13000
    },
    "fg_cobra_tactical": {
        "id": "fg_cobra_tactical",
        "name": "Empuñadura Strike Industries Cobra Tactical",
        "category": "foregrip",
        "ergo_delta": 7.0,
        "recoil_pct_delta": -1.5,
        "weight_delta_kg": 0.07,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 3,
        "price_rubles": 26500
    },
    "fg_hera_cqr": {
        "id": "fg_hera_cqr",
        "name": "Empuñadura frontal Hera Arms CQR",
        "category": "foregrip",
        "ergo_delta": 6.0,
        "recoil_pct_delta": -2.5,
        "weight_delta_kg": 0.16,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 4,
        "price_rubles": 34000
    },
    "fg_tangodown_stubby": {
        "id": "fg_tangodown_stubby",
        "name": "Empuñadura TangoDown Stubby BGV-MK46K",
        "category": "foregrip",
        "ergo_delta": 4.0,
        "recoil_pct_delta": -2.0,
        "weight_delta_kg": 0.11,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 15500
    },
    # --- MIRAS Y ÓPTICAS ADICIONALES ---
    "optic_eotech_vudu": {
        "id": "optic_eotech_vudu",
        "name": "Visor EOTech Vudu 1-6x24 30mm",
        "category": "optic",
        "ergo_delta": -3.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.57,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 4,
        "price_rubles": 92000
    },
    "optic_sig_tango6t": {
        "id": "optic_sig_tango6t",
        "name": "Visor SIG TANGO6T 1-6x24 30mm",
        "category": "optic",
        "ergo_delta": -2.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.54,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 96000
    },
    "optic_trijicon_acog": {
        "id": "optic_trijicon_acog",
        "name": "Mira Trijicon ACOG TA01NSN 4x32",
        "category": "optic",
        "ergo_delta": -2.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.40,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 38000
    },
    "optic_elcan_specter": {
        "id": "optic_elcan_specter",
        "name": "Visor ELCAN SpecterDR 1x/4x",
        "category": "optic",
        "ergo_delta": -4.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.66,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 3,
        "price_rubles": 52000
    },
    "optic_vortex_uh1": {
        "id": "optic_vortex_uh1",
        "name": "Mira holográfica Vortex Razor AMG UH-1",
        "category": "optic",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.31,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 34000
    },
    "optic_holosun_hs401": {
        "id": "optic_holosun_hs401",
        "name": "Punto rojo Holosun HS401G5 (con Láser)",
        "category": "optic",
        "ergo_delta": -1.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.21,
        "velocity_delta_pct": 0.0,
        "trader": "Skier",
        "loyalty_level": 2,
        "price_rubles": 24500
    },
    "optic_trijicon_rmr": {
        "id": "optic_trijicon_rmr",
        "name": "Micro punto rojo Trijicon RMR",
        "category": "optic",
        "ergo_delta": 0.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.04,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 23000
    },
    "optic_nightforce_atacr": {
        "id": "optic_nightforce_atacr",
        "name": "Visor largo alcance Nightforce ATACR 7-35x56",
        "category": "optic",
        "ergo_delta": -6.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 1.11,
        "velocity_delta_pct": 0.0,
        "trader": "Jaeger",
        "loyalty_level": 4,
        "price_rubles": 115000
    },
    # --- BOCACHAS Y SILENCIADORES ADICIONALES ---
    "muzzle_surefire_rc2": {
        "id": "muzzle_surefire_rc2",
        "name": "Silenciador SureFire SOCOM556-RC2 5.56x45",
        "category": "muzzle",
        "ergo_delta": -15.0,
        "recoil_pct_delta": -11.0,
        "weight_delta_kg": 0.48,
        "velocity_delta_pct": 1.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 76000
    },
    "muzzle_saker_asr": {
        "id": "muzzle_saker_asr",
        "name": "Silenciador SilencerCo Saker ASR 556 5.56x45",
        "category": "muzzle",
        "ergo_delta": -17.0,
        "recoil_pct_delta": -13.0,
        "weight_delta_kg": 0.56,
        "velocity_delta_pct": 1.5,
        "trader": "Mechanic",
        "loyalty_level": 4,
        "price_rubles": 92000
    },
    "muzzle_kac_qdc_762": {
        "id": "muzzle_kac_qdc_762",
        "name": "Silenciador KAC PRS/QDC 7.62x51",
        "category": "muzzle",
        "ergo_delta": -18.0,
        "recoil_pct_delta": -12.0,
        "weight_delta_kg": 0.59,
        "velocity_delta_pct": 1.0,
        "trader": "Peacekeeper",
        "loyalty_level": 4,
        "price_rubles": 84000
    },
    "muzzle_osprey9": {
        "id": "muzzle_osprey9",
        "name": "Silenciador SilencerCo Osprey 9 9x19",
        "category": "muzzle",
        "ergo_delta": -10.0,
        "recoil_pct_delta": -8.0,
        "weight_delta_kg": 0.31,
        "velocity_delta_pct": 1.0,
        "trader": "Peacekeeper",
        "loyalty_level": 2,
        "price_rubles": 38000
    },
    "muzzle_zenit_dtk4m": {
        "id": "muzzle_zenit_dtk4m",
        "name": "Silenciador Zenit DTK-4M 7.62x39",
        "category": "muzzle",
        "ergo_delta": -16.0,
        "recoil_pct_delta": -9.0,
        "weight_delta_kg": 0.52,
        "velocity_delta_pct": 1.0,
        "trader": "Skier",
        "loyalty_level": 3,
        "price_rubles": 49000
    },
    # --- PISTOLETES ADICIONALES ---
    "pg_b5_type23": {
        "id": "pg_b5_type23",
        "name": "Pistolete B5 Systems Type 23 P-Grip (AR-15)",
        "category": "pistol_grip",
        "ergo_delta": 10.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.08,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 2,
        "price_rubles": 12500
    },
    "pg_daniel_defense": {
        "id": "pg_daniel_defense",
        "name": "Pistolete Daniel Defense Enhanced (AR-15)",
        "category": "pistol_grip",
        "ergo_delta": 11.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.09,
        "velocity_delta_pct": 0.0,
        "trader": "Peacekeeper",
        "loyalty_level": 3,
        "price_rubles": 18500
    },
    "pg_aeroknox_orion": {
        "id": "pg_aeroknox_orion",
        "name": "Pistolete Aeroknox Orion (AR-15)",
        "category": "pistol_grip",
        "ergo_delta": 12.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.11,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 4,
        "price_rubles": 29000
    },
    "pg_hk_psg1": {
        "id": "pg_hk_psg1",
        "name": "Pistolete HK Ergo PSG-1 Style (AR-15)",
        "category": "pistol_grip",
        "ergo_delta": 14.0,
        "recoil_pct_delta": 0.0,
        "weight_delta_kg": 0.15,
        "velocity_delta_pct": 0.0,
        "trader": "Mechanic",
        "loyalty_level": 4,
        "price_rubles": 36000
    }
}


# Mapeo de piezas a imágenes reales de caché EFT
ATTACHMENT_IMAGE_KEYS: Dict[str, str] = {
    # Cañones
    "barrel_m4_260mm": "p_urx31",
    "barrel_m4_370mm": "p_urx31",
    "barrel_m4_406mm": "p_urx31",
    "barrel_ak74_std": "p_b10m",
    "barrel_spear_13in": "p_urx31",
    "barrel_sa58_11in": "p_urx31",
    "barrel_sa58_21in": "p_urx31",
    "barrel_mp133_510mm": "p_mp133_forestock",
    "barrel_mp133_660mm": "p_mp133_forestock",
    "barrel_vector_std": "p_urx31",
    "barrel_dvl_integral": "p_mp5sd_supp",
    "barrel_mk47_406mm": "p_urx31",
    # Bocachas & Silenciadores
    "muzzle_m4_birdcage": "p_dtk1",
    "muzzle_m4_kac_qdss": "p_prs_qdc",
    "muzzle_m4_thunderbeast": "p_hybrid46",
    "muzzle_m4_wave": "p_saker",
    "muzzle_ak_dtk1": "p_dtk1",
    "muzzle_ak_rotor43": "p_pbs4",
    "muzzle_ak_waffel": "p_rotex2",
    "muzzle_spear_slx": "p_slx68",
    "muzzle_sa58_prs": "p_prs_qdc",
    "muzzle_mp133_gk02": "p_dtk1",
    "muzzle_mp133_salvo": "p_salvo12",
    "muzzle_vector_silencer": "p_mp5sd_supp",
    "muzzle_mk47_brake": "p_dtk1",
    # Guardamanos
    "hg_m4_moe": "p_moe_ak",
    "hg_m4_ris2": "p_urx31",
    "hg_m4_mk16": "p_urx31",
    "hg_ak_b10m": "p_b10m",
    "hg_ak_b30": "p_b10m",
    "hg_spear_std": "p_urx31",
    "hg_sa58_quad": "p_urx31",
    "hg_mp133_cust": "p_mp133_forestock",
    "hg_mk47_std": "p_urx31",
    # Empuñaduras frontales
    "fg_magpul_rvg": "p_rvg",
    "fg_fortis_shift": "p_uvg",
    "fg_bcm_gunfighter": "p_kac_vfg",
    "fg_se5_express": "p_se5",
    "fg_zenit_rk2": "p_kac_vfg",
    # Pistoletes
    "pg_std_ar": "p_p226_grip",
    "pg_magpul_moe_ar": "p_moe_ak",
    "pg_ergo_deluxe": "p_rk3",
    "pg_gral_s": "p_rk3",
    "pg_stark_ar": "p_rk3",
    "pg_ak_std": "p_rk3",
    "pg_ak_rk3": "p_rk3",
    "pg_mp133_pistol": "p_mp133_grip",
    # Culatas
    "stock_colt_buff": "p_moe_stock",
    "stock_magpul_ctr": "p_moe_stock",
    "stock_sopmod": "p_moe_stock",
    "stock_moe_pad": "p_moe_stock",
    "stock_magpul_prs": "p_moe_stock",
    "stock_ak_pt1": "p_pt3",
    "stock_ak_pt3": "p_pt3",
    "stock_mp133_std": "p_m870_sga",
    "stock_mp133_poly": "p_m870_moe",
    "stock_vector_std": "p_pt3",
    "stock_dvl_folding": "p_pt3",
    # Miras / Ópticas
    "optic_eotech_exps3": "p_exps3",
    "optic_vortex_razor": "p_vudu",
    "optic_aimpoint_t1": "p_micro_t1",
    "optic_pk06": "p_micro_t1",
    "optic_okp7": "p_pso1",
    "optic_valday": "p_vudu",
    "optic_schmidt_bender": "p_vudu",
    # Cargadores
    "mag_stanag_30": "p_sr3m_mag",
    "mag_pmag_30": "p_sr3m_mag",
    "mag_pmag_d60": "p_pmag_d60",
    "mag_ak_std_30": "p_6l31",
    "mag_ak_rpk_60": "p_x5_drum",
    "mag_spear_20": "p_sr3m_mag",
    "mag_spear_25": "p_sr3m_mag",
    "mag_sa58_20": "p_sr3m_mag",
    "mag_sa58_30": "p_sr3m_mag",
    "mag_mp133_6": "p_mp133_forestock",
    "mag_mp133_8": "p_mp133_forestock",
    "mag_vector_30": "p_sr3m_mag",
    "mag_dvl_10": "p_sr3m_mag",
    # Dispositivos tácticos
    "tac_steiner_lastac": "p_ncstar_laser",
    "tac_an_peq15": "p_klesch2p",
    "tac_holosun_ls321": "p_klesch2p",
    "tac_ncstar_blue": "p_ncstar_laser",
    "tac_zenit_perst3": "p_klesch2p",
    "tac_steiner_dbal_pl": "p_klesch2p",
    "tac_surefire_x400": "p_klesch2p",
    "tac_olight_baldr_pro": "p_klesch2p",
    "tac_zenit_klesch2p": "p_klesch2p",
    "tac_zenit_klesch2u": "p_klesch2p",
    "tac_surefire_xc1": "p_ncstar_laser",
    "tac_mawl_c1": "p_klesch2p",
    "tac_la5b_peq": "p_klesch2p",
    "tac_ultrafire_501b": "p_ncstar_laser",
    # Empuñaduras frontales adicionales
    "fg_zenit_rk1": "p_kac_vfg",
    "fg_zenit_rk1_b25u": "p_kac_vfg",
    "fg_zenit_rk0": "p_rvg",
    "fg_magpul_afg": "p_se5",
    "fg_cobra_tactical": "p_se5",
    "fg_hera_cqr": "p_uvg",
    "fg_tangodown_stubby": "p_rvg",
    # Ópticas adicionales
    "optic_eotech_vudu": "p_vudu",
    "optic_sig_tango6t": "p_vudu",
    "optic_trijicon_acog": "p_pso1",
    "optic_elcan_specter": "p_vudu",
    "optic_vortex_uh1": "p_exps3",
    "optic_holosun_hs401": "p_micro_t1",
    "optic_trijicon_rmr": "p_micro_t1",
    "optic_nightforce_atacr": "p_vudu",
    # Bocachas adicionales
    "muzzle_surefire_rc2": "p_saker",
    "muzzle_saker_asr": "p_saker",
    "muzzle_kac_qdc_762": "p_prs_qdc",
    "muzzle_osprey9": "p_mp5sd_supp",
    "muzzle_zenit_dtk4m": "p_pbs4",
    # Pistoletes adicionales
    "pg_b5_type23": "p_moe_ak",
    "pg_daniel_defense": "p_rk3",
    "pg_aeroknox_orion": "p_rk3",
    "pg_hk_psg1": "p_rk3",
}


def _load_wiki_weapon_mods() -> None:
    """Fusiona el catálogo oficial extendido de la Wiki (data/weapon_mods_wiki.json) en ATTACHMENTS_CATALOG."""
    candidates = [
        os.path.join(BASE_DIR, "data", "weapon_mods_wiki.json"),
        os.path.join(BUNDLE_DIR, "data", "weapon_mods_wiki.json"),
    ]
    existing_names = {v.get("name", "").strip().lower() for v in ATTACHMENTS_CATALOG.values()}
    for path in candidates:
        if not os.path.isfile(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as fh:
                items = json.load(fh)
            for item in items:
                pid = item.get("id")
                pname = str(item.get("name") or "").strip()
                if not pid or not pname or pid in ATTACHMENTS_CATALOG:
                    continue
                if pname.lower() in existing_names:
                    continue
                ATTACHMENTS_CATALOG[pid] = item
                existing_names.add(pname.lower())
            break
        except Exception:
            continue


_load_wiki_weapon_mods()


_WIKI_ICON_CACHE: Dict[str, str] = {}
_COMPAT_CACHE: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}

# Armas que poseen riel lateral dovetail ruso compatible con ópticas dovetail (PSO-1, NSPU-M, 1P78, etc.)
DOVETAIL_WEAPONS: Set[str] = {
    "ak74n", "ak74m", "akm", "akmn", "akms", "akmsn", "aks74n", "aks74un",
    "ak101", "ak102", "ak103", "ak104", "ak105", "rpk16", "svds", "vss",
    "asval", "pp19", "saiga9", "saiga12", "sks", "vpo136", "vpo209",
    "sr3m", "9a91", "vsk94", "sag_ak545", "sag_ak545_short", "pkp", "pkm",
    "svt40", "avt40",
}

_DOVETAIL_OPTIC_RE = re.compile(
    r"\b(?:dovetail|pso-?1\w*|nspu(?:-m)?|1p78|1p69|1p59|ekp-1s-03|ekp-8-02|pk-aa|obzor|tyulpan|tulpan|usp-1|kashtan)\b"
    r"|okp-7[^\n]*dovetail",
    re.IGNORECASE,
)

# Regex de propietarios de plataforma/modelo con límites de palabra para evitar falsos positivos (ej. "ak" dentro de "sako")
_PLATFORM_OWNER_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("sako", re.compile(r"\bsako\b|\btrg\s*m10\b", re.IGNORECASE)),
    ("qbz", re.compile(r"\bqbz\b", re.IGNORECASE)),
    ("type20", re.compile(r"\btype\s*20\b", re.IGNORECASE)),
    ("nl545", re.compile(r"\bnl545\b", re.IGNORECASE)),
    ("tkpd", re.compile(r"\btkpd\b", re.IGNORECASE)),
    ("mxlr", re.compile(r"\bmxlr\b", re.IGNORECASE)),
    ("aa12", re.compile(r"\baa-?12\b", re.IGNORECASE)),
    ("m82a1", re.compile(r"\bm82a1\b", re.IGNORECASE)),
    ("ak50", re.compile(r"\bak-?50\b", re.IGNORECASE)),
    ("ak308", re.compile(r"\bak-?308\b|\bsaiga-?308\b", re.IGNORECASE)),
    ("hk417", re.compile(r"\bhk\s*417\b|\bg28\b", re.IGNORECASE)),
    ("hk416", re.compile(r"\bhk\s*416\b", re.IGNORECASE)),
    ("mk47", re.compile(r"\bmk\s*47\b|\bmutant\b", re.IGNORECASE)),
    ("rd704", re.compile(r"\brd-?704\b", re.IGNORECASE)),
    ("m4_ar15", re.compile(r"\bar-?15\b|\bm4a1\b|\bm4\b|\btx-?15\b|\badar\b|\bm16\b", re.IGNORECASE)),
    ("ar10", re.compile(r"\bar-?10\b|\bsr-?25\b|\brsass\b", re.IGNORECASE)),
    ("m1a", re.compile(r"\bm1a\b|\bm14\b", re.IGNORECASE)),
    ("sa58", re.compile(r"\bsa-?58\b|\bfal\b", re.IGNORECASE)),
    ("aug", re.compile(r"\baug\b|\bsteyr\b", re.IGNORECASE)),
    ("mdr", re.compile(r"\bmdr\b", re.IGNORECASE)),
    ("g36", re.compile(r"\bg36\b", re.IGNORECASE)),
    ("scar", re.compile(r"\bscar\b", re.IGNORECASE)),
    ("spear", re.compile(r"\bspear\b|\bmcx\s*spear\b", re.IGNORECASE)),
    ("mcx", re.compile(r"\bmcx\b(?!\s*spear)", re.IGNORECASE)),
    ("m700", re.compile(r"\bm700\b|\bpro\s*700\b|\baics\b", re.IGNORECASE)),
    ("mosin", re.compile(r"\bmosin\b", re.IGNORECASE)),
    ("dvl", re.compile(r"\bdvl(?:-?10)?\b", re.IGNORECASE)),
    ("sv98", re.compile(r"\bsv-?98\b", re.IGNORECASE)),
    ("t5000", re.compile(r"\bt-?5000\b|\borsis\b", re.IGNORECASE)),
    ("axmc", re.compile(r"\baxmc\b", re.IGNORECASE)),
    ("vpo215", re.compile(r"\bvpo-?215\b|\bgornostay\b", re.IGNORECASE)),
    ("mk18", re.compile(r"\bmk-?18\b", re.IGNORECASE)),
    ("svds", re.compile(r"\bsvds?\b", re.IGNORECASE)),
    ("svt", re.compile(r"\bsvt-?40\b|\bavt-?40\b", re.IGNORECASE)),
    ("sks", re.compile(r"\bsks\b", re.IGNORECASE)),
    ("vss_val", re.compile(r"\bvss\b|\bas\s*val\b", re.IGNORECASE)),
    ("sr3m", re.compile(r"\bsr-?3m?\b", re.IGNORECASE)),
    ("9a91", re.compile(r"\b9a-?91\b|\bvsk-?94\b", re.IGNORECASE)),
    ("sr2m", re.compile(r"\bsr-?2m?\b", re.IGNORECASE)),
    ("sr1mp", re.compile(r"\bsr-?1mp\b", re.IGNORECASE)),
    ("mp133", re.compile(r"\bmp-?133\b", re.IGNORECASE)),
    ("mp153", re.compile(r"\bmp-?153\b", re.IGNORECASE)),
    ("mp155", re.compile(r"\bmp-?155\b", re.IGNORECASE)),
    ("mp43", re.compile(r"\bmp-?43\b|\bmp-?18\b", re.IGNORECASE)),
    ("m870", re.compile(r"\bm870\b|\bremington\s*870\b", re.IGNORECASE)),
    ("m590", re.compile(r"\bm590\b|\bmossberg\b", re.IGNORECASE)),
    ("benelli", re.compile(r"\bbenelli\b|\bm3\s*super\b", re.IGNORECASE)),
    ("saiga12", re.compile(r"\bsaiga-?12\b|\bsok-?12\b", re.IGNORECASE)),
    ("toz106", re.compile(r"\btoz-?106\b|\bmt-?255\b", re.IGNORECASE)),
    ("ks23", re.compile(r"\bks-?23\b", re.IGNORECASE)),
    ("pp19", re.compile(r"\bpp-?19(?:-01)?\b|\bsaiga-?9\b|\bvityaz\b", re.IGNORECASE)),
    ("p90", re.compile(r"\bp90\b", re.IGNORECASE)),
    ("mp7", re.compile(r"\bmp7\b", re.IGNORECASE)),
    ("mp5", re.compile(r"\bmp5\b", re.IGNORECASE)),
    ("mp9", re.compile(r"\bmp9\b", re.IGNORECASE)),
    ("mpx", re.compile(r"\bmpx\b", re.IGNORECASE)),
    ("vector", re.compile(r"\bvector\b|\bkriss\b", re.IGNORECASE)),
    ("ump", re.compile(r"\bump(?:\s*45)?\b", re.IGNORECASE)),
    ("uzi_pro", re.compile(r"\buzi\s*pro\b", re.IGNORECASE)),
    ("uzi", re.compile(r"\buzi\b(?!\s*pro)", re.IGNORECASE)),
    ("ppsh", re.compile(r"\bppsh\b", re.IGNORECASE)),
    ("kedr", re.compile(r"\bkedr\b|\bklin\b|\bpp-?91\b|\bpp-?9\b", re.IGNORECASE)),
    ("glock", re.compile(r"\bglock\b", re.IGNORECASE)),
    ("p226", re.compile(r"\bp226\b", re.IGNORECASE)),
    ("usp", re.compile(r"\busp\b", re.IGNORECASE)),
    ("m9a3", re.compile(r"\bm9a3\b|\bberetta\b|\bcx4\b", re.IGNORECASE)),
    ("five_seven", re.compile(r"\bfive-?seven\b", re.IGNORECASE)),
    ("deagle", re.compile(r"\bdesert\s*eagle\b|\bdeagle\b", re.IGNORECASE)),
    ("rsh12", re.compile(r"\brsh-?12\b|\bash-?12\b", re.IGNORECASE)),
    ("pkm", re.compile(r"\bpkm\b|\bpkp\b|\bpk\b(?=\s+(?:zenit|polymer|wooden|folding|barrel|stock|grip|muzzle|rail))", re.IGNORECASE)),
    ("rpd", re.compile(r"\brpd\b", re.IGNORECASE)),
    ("m60", re.compile(r"\bm60\b", re.IGNORECASE)),
    ("rpk16", re.compile(r"\brpk-?16\b", re.IGNORECASE)),
    ("ak", re.compile(r"\bak(?:m|mn|ms|msn|s|74|74m|74n|10[1-5]|12|15|-?\d{2,3})?\b|\bkalashnikov\b|\bizhmash\b|\bzenit\s*(?:b-\d|pt-|rk-3|dtk)\b|\bsag\s+ak\b|\bvepr\b", re.IGNORECASE)),
    ("stm9", re.compile(r"\bstm-?9\b", re.IGNORECASE)),
    ("velociraptor", re.compile(r"\bvelociraptor\b", re.IGNORECASE)),
    ("famas", re.compile(r"\bfamas\b", re.IGNORECASE)),
    ("pl15", re.compile(r"\bpl-?15\b", re.IGNORECASE)),
    ("m1911", re.compile(r"\bm1911\b|\b1911\b|\bm45a1\b", re.IGNORECASE)),
    ("aps", re.compile(r"\baps\b|\bapb\b|\bpb\b|\bpm\b|\bmakarov\b|\btt\b", re.IGNORECASE)),
    ("rhino", re.compile(r"\brhino\b|\bchiappa\b", re.IGNORECASE)),
    ("rfb", re.compile(r"\brfb\b", re.IGNORECASE)),
    ("vpo209", re.compile(r"\bvpo-?209\b", re.IGNORECASE)),
    ("vpo136", re.compile(r"\bvpo-?136\b", re.IGNORECASE)),
    ("pk06_no", re.compile(r"\b__never__\b")),
]

# Expresiones de calibre explícito dentro del nombre del accesorio
_CALIBER_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("5.56", re.compile(r"5\.56(?:x45)?|\b223\b", re.IGNORECASE)),
    ("5.45", re.compile(r"5\.45(?:x39)?", re.IGNORECASE)),
    ("7.62x51", re.compile(r"7\.62x51|\b\.308\b", re.IGNORECASE)),
    ("7.62x54r", re.compile(r"7\.62x54r?", re.IGNORECASE)),
    ("7.62x39", re.compile(r"7\.62x39", re.IGNORECASE)),
    ("6.8x51", re.compile(r"6\.8x51|\.277", re.IGNORECASE)),
    (".300", re.compile(r"\.300\s*(?:blk|blackout)?", re.IGNORECASE)),
    (".338", re.compile(r"\.338", re.IGNORECASE)),
    (".366", re.compile(r"\.366", re.IGNORECASE)),
    ("9x39", re.compile(r"9x39", re.IGNORECASE)),
    ("9x19", re.compile(r"9x19|\b9mm\b", re.IGNORECASE)),
    ("9x18", re.compile(r"9x18", re.IGNORECASE)),
    ("9x21", re.compile(r"9x21", re.IGNORECASE)),
    (".45", re.compile(r"\.45(?:\s*acp)?", re.IGNORECASE)),
    ("4.6x30", re.compile(r"4\.6x30", re.IGNORECASE)),
    ("5.7x28", re.compile(r"5\.7x28", re.IGNORECASE)),
    ("7.62x25", re.compile(r"7\.62x25", re.IGNORECASE)),
    (".50ae", re.compile(r"\.50\s*ae", re.IGNORECASE)),
    (".50bmg", re.compile(r"\.50\s*bmg|12\.7x99", re.IGNORECASE)),
    ("12.7x55", re.compile(r"12\.7x55", re.IGNORECASE)),
    ("12ga", re.compile(r"\b12ga\b|\b12/70\b|\b12/76\b|\b12\s*gauge\b|\b12k\b", re.IGNORECASE)),
    ("20ga", re.compile(r"\b20ga\b|\b20/70\b", re.IGNORECASE)),
    ("23mm", re.compile(r"23x75|\b23mm\b", re.IGNORECASE)),
    ("5.8x42", re.compile(r"5\.8x42", re.IGNORECASE)),
    ("9.3x64", re.compile(r"9\.3x64", re.IGNORECASE)),
    (".357", re.compile(r"\.357", re.IGNORECASE)),
]


def _weapon_caliber_tag(cal: str) -> str:
    c = cal.lower()
    if "5.56" in c:
        return "5.56"
    if "5.45" in c:
        return "5.45"
    if "7.62x51" in c:
        return "7.62x51"
    if "7.62x54" in c:
        return "7.62x54r"
    if "7.62x39" in c:
        return "7.62x39"
    if "6.8x51" in c or ".277" in c:
        return "6.8x51"
    if ".300" in c:
        return ".300"
    if ".338" in c:
        return ".338"
    if ".366" in c:
        return ".366"
    if "9x39" in c:
        return "9x39"
    if "9x19" in c:
        return "9x19"
    if "9x18" in c:
        return "9x18"
    if "9x21" in c:
        return "9x21"
    if ".45" in c:
        return ".45"
    if "4.6" in c:
        return "4.6x30"
    if "5.7" in c:
        return "5.7x28"
    if "7.62x25" in c:
        return "7.62x25"
    if ".50 ae" in c:
        return ".50ae"
    if ".50 bmg" in c or "12.7x99" in c:
        return ".50bmg"
    if "12.7x55" in c:
        return "12.7x55"
    if "23x75" in c:
        return "23mm"
    if "20/70" in c:
        return "20ga"
    if "12/" in c or "12g" in c:
        return "12ga"
    return ""


def _extract_part_owners(name: str) -> Set[str]:
    owners: Set[str] = set()
    for tag, pat in _PLATFORM_OWNER_PATTERNS:
        if pat.search(name):
            owners.add(tag)
    return owners


def _extract_part_calibers(name: str) -> Set[str]:
    cals: Set[str] = set()
    for tag, pat in _CALIBER_PATTERNS:
        if pat.search(name):
            cals.add(tag)
    return cals


def _weapon_accepted_owners(wid: str, cat: str, cal_tag: str, slot_name: str) -> Set[str]:
    """Devuelve las etiquetas de plataforma cuyas piezas con propietario explícito pueden entrar en el arma."""
    w = wid.lower()
    owners: Set[str] = set()
    is_ar15_family = w in {"m4a1", "tx15", "adar"}
    is_ak_rifle = (
        w.startswith(("ak74", "akm", "ak10", "ak12", "aks", "rpk", "sag_", "vpo136", "vpo209"))
        and w not in {"ak50"}
    )

    if is_ar15_family:
        owners.add("m4_ar15")
    if w == "hk416":
        owners.add("hk416")
        if slot_name in {"pistol_grip", "stock", "magazine"}:
            owners.add("m4_ar15")
    if w == "stm9":
        owners.add("stm9")
        if slot_name in {"pistol_grip", "stock", "handguard"}:
            owners.add("m4_ar15")
    if w in {"mk47", "rd704"}:
        owners.add(w)
        if slot_name in {"pistol_grip", "stock"}:
            owners.add("m4_ar15")
        if w == "rd704" and slot_name in {"handguard", "magazine", "muzzle"}:
            owners.add("ak")
        if w == "mk47" and slot_name in {"magazine", "muzzle"}:
            owners.add("ak")
    if w == "velociraptor":
        owners.add("velociraptor")
        if slot_name in {"pistol_grip", "stock", "handguard"}:
            owners.add("ak")
    if is_ak_rifle:
        owners.add("ak")
        if w == "rpk16":
            owners.add("rpk16")
        if w == "vpo136":
            owners.add("vpo136")
        if w == "vpo209":
            owners.add("vpo209")
        if w in {"ak12", "rpk16"} and slot_name == "stock":
            owners.add("m4_ar15")
    if w in {"sr25", "rsass"}:
        owners.add("ar10")
        if slot_name in {"pistol_grip", "stock"}:
            owners.add("m4_ar15")
    if w in {"g28"}:
        owners.add("hk417")
        if slot_name in {"pistol_grip", "stock"}:
            owners.add("m4_ar15")
    if w == "m1a":
        owners.add("m1a")
    if w == "sa58":
        owners.add("sa58")
    if w in {"scar_l", "scar_h"}:
        owners.add("scar")
        if slot_name in {"pistol_grip"} or (w == "scar_l" and slot_name == "magazine"):
            owners.add("m4_ar15")
        if w == "scar_h" and slot_name == "stock":
            owners.add("m4_ar15")
    if w in {"mdr_556", "mdr_762"}:
        owners.add("mdr")
        if w == "mdr_556" and slot_name == "magazine":
            owners.add("m4_ar15")
        if w == "mdr_762" and slot_name == "magazine":
            owners.add("ar10")
    if w in {"aug_a1", "aug_a3"}:
        owners.add("aug")
    if w == "g36":
        owners.add("g36")
    if w == "mcx300":
        owners.add("mcx")
        if slot_name in {"pistol_grip", "stock", "magazine"}:
            owners.add("m4_ar15")
    if w == "spear":
        owners.add("spear")
        if slot_name in {"pistol_grip", "stock"}:
            owners.add("m4_ar15")
        if slot_name == "magazine":
            owners.add("ar10")
    if w == "dvl10":
        owners.add("dvl")
    if w == "m700":
        owners.add("m700")
    if w == "sv98":
        owners.add("sv98")
    if w == "t5000":
        owners.add("t5000")
    if w == "axmc":
        owners.add("axmc")
    if w in {"mosin_sniper", "mosin_inf"}:
        owners.add("mosin")
    if w == "vpo215":
        owners.add("vpo215")
    if w == "mk18":
        owners.add("mk18")
    if w == "ak50":
        owners.add("ak50")
    if w == "svds":
        owners.add("svds")
    if w in {"svt40", "avt40"}:
        owners.add("svt")
    if w == "sks":
        owners.add("sks")
        if slot_name == "stock":
            owners.add("ak")
    if w in {"vss", "asval"}:
        owners.add("vss_val")
    if w == "sr3m":
        owners.add("sr3m")
        if slot_name == "magazine":
            owners.add("vss_val")
    if w in {"9a91", "vsk94"}:
        owners.add("9a91")
    if w in {"sr2m", "sr2"}:
        owners.add("sr2m")
    if w == "sr1mp":
        owners.add("sr1mp")
    if w in {"mp133", "mp153", "mp155"}:
        owners.add(w)
        # MP-133/MP-153 comparten culatas/pistoletes/tubos en Tarkov
        if slot_name in {"stock", "pistol_grip", "magazine"}:
            owners.update({"mp133", "mp153"})
    if w == "m870":
        owners.add("m870")
    if w == "m590a1":
        owners.add("m590")
    if w == "benelli_m3":
        owners.add("benelli")
    if w == "saiga12":
        owners.add("saiga12")
        if slot_name in {"pistol_grip", "stock"}:
            owners.add("ak")
    if w == "toz106":
        owners.add("toz106")
    if w == "ks23m":
        owners.add("ks23")
    if w in {"pp19", "saiga9"}:
        owners.add("pp19")
        if slot_name in {"pistol_grip", "stock", "handguard"}:
            owners.add("ak")
    if w == "p90":
        owners.add("p90")
    if w in {"mp7a1", "mp7a2"}:
        owners.add("mp7")
    if w in {"mp5", "mp5k"}:
        owners.add("mp5")
    if w in {"mp9", "mp9n"}:
        owners.add("mp9")
    if w == "mpx":
        owners.add("mpx")
        if slot_name in {"pistol_grip", "stock"}:
            owners.add("m4_ar15")
    if w in {"vector45", "vector9"}:
        owners.add("vector")
    if w == "ump45":
        owners.add("ump")
    if w == "uzi":
        owners.add("uzi")
    if w == "uzi_pro":
        owners.add("uzi_pro")
    if w == "ppsh41":
        owners.add("ppsh")
    if w in {"kedr", "kedrb", "klin"}:
        owners.add("kedr")
    if w in {"glock17", "glock18c"}:
        owners.add("glock")
    if w == "p226r":
        owners.add("p226")
    if w == "usp45":
        owners.add("usp")
    if w == "m9a3":
        owners.add("m9a3")
    if w == "five_seven":
        owners.add("five_seven")
    if w in {"deagle_l5", "deagle_xix"}:
        owners.add("deagle")
    if w == "rsh12":
        owners.add("rsh12")
    if w in {"pkm", "pkp"}:
        owners.add("pkm")
        if slot_name == "pistol_grip":
            owners.add("ak")
    if w == "rpd":
        owners.add("rpd")
    if w == "m60e4":
        owners.add("m60")

    # Fallback para variantes no listadas arriba
    if not owners and w:
        owners.add(w)
    return owners


def _are_calibers_compatible(weapon_cal_tag: str, part_cals: Set[str], slot_name: str) -> bool:
    """Verifica que si la pieza declara calibre explícito, sea compatible con el calibre del arma."""
    if not part_cals:
        return True
    if not weapon_cal_tag:
        return True
    if weapon_cal_tag in part_cals:
        return True
    # Compatibilidad real de bocachas/supresores NATO .30 cal (7.62x51 <-> 6.8x51)
    if slot_name == "muzzle":
        if weapon_cal_tag == "6.8x51" and "7.62x51" in part_cals:
            return True
        if weapon_cal_tag == "7.62x51" and "6.8x51" in part_cals:
            return True
        if weapon_cal_tag == ".300" and "5.56" in part_cals:
            return False
        if weapon_cal_tag == "5.56" and ".300" in part_cals:
            return False
    return False


def _resolve_wiki_icon_key(part_id: str) -> str:
    """Asigna uno de los 45 íconos reales p_*.png existentes según categoría y nombre de la pieza wiki_*."""
    if part_id in _WIKI_ICON_CACHE:
        return _WIKI_ICON_CACHE[part_id]

    part = ATTACHMENTS_CATALOG.get(part_id) or {}
    cat = (part.get("category") or "").lower()
    name = (part.get("name") or part_id).lower()

    if cat == "muzzle":
        if "salvo" in name:
            icon = "p_salvo12"
        elif any(k in name for k in ("choke", "gk-02", "12ga", "12/70", "12k", "monster claw", "salvo")):
            icon = "p_remington_choke"
        elif any(k in name for k in ("mp5sd", "sd ", "osprey", "omega 9", "illusion", "srd9", "alpha 9", "rotex")):
            icon = "p_mp5sd_supp"
        elif any(k in name for k in ("slx", "srd762", "hx-qd", "ultra 5", "qdc")):
            icon = "p_slx68"
        elif any(k in name for k in ("pbs", "dtk-4", "tgp-a", "waff", "hexagon", "rotor")):
            icon = "p_pbs4"
        elif any(k in name for k in ("saker", "rc2", "socom", "nt-4", "wave", "silencer", "suppressor")):
            icon = "p_saker"
        elif any(k in name for k in ("hybrid", "omega 45", "ti-rant", "thunder beast")):
            icon = "p_hybrid46"
        elif any(k in name for k in ("dtk", "ak-", "akm", "jmac", "zenit", "svds", "mosin", "7.62x54")):
            icon = "p_dtk1"
        elif any(k in name for k in ("7.62x51", "6.8x51", ".338", "prs", "lantac", "muzzle brake")):
            icon = "p_prs_qdc"
        else:
            icon = "p_mini_monster"
    elif cat == "optic":
        if _DOVETAIL_OPTIC_RE.search(name):
            icon = "p_pso1"
        elif any(k in name for k in (
            "scope", "vudu", "razor", "valday", "acog", "elcan", "specter", "nightforce",
            "march", "schmidt", "burris", "tango", "atacr", "flir", "reap", "thermal",
            "3-10", "3-12", "3-24", "1-6", "1-8", "1-4", "2-10", "4-16", "5-25", "7-35",
            "2.5x", "3.5x", "4x", "6x", "8x", "10x", "12x", "16x", "24x", "hamr", "bravo4",
        )):
            icon = "p_vudu"
        elif any(k in name for k in ("eotech", "holographic", "exps", "xps", "uh-1")):
            icon = "p_exps3"
        else:
            icon = "p_micro_t1"
    elif cat == "foregrip":
        if any(k in name for k in ("afg", "angled", "cobra", "se-5", "fortis", "shift")):
            icon = "p_se5"
        elif any(k in name for k in ("rk-2", "uvg", "hera", "cqr")):
            icon = "p_uvg"
        elif any(k in name for k in ("kac", "rk-1", "rk-0", "vertical")):
            icon = "p_kac_vfg"
        else:
            icon = "p_rvg"
    elif cat == "pistol_grip":
        if any(k in name for k in ("mp-133", "mp-153", "mp-155", "m870", "m590", "shotgun")):
            icon = "p_mp133_grip"
        elif any(k in name for k in ("glock", "p226", "m9a3", "usp", "five-seven", "deagle", "desert eagle", "m1911")):
            icon = "p_p226_grip"
        elif any(k in name for k in ("ak", "rk-3", "zenit", "izhmash", "saiga", "pkm")):
            icon = "p_rk3"
        else:
            icon = "p_moe_ak"
    elif cat == "stock":
        if any(k in name for k in ("mp-133", "mp-153", "mp-155", "m870", "m590", "benelli", "saiga-12", "sga")):
            icon = "p_m870_sga"
        elif any(k in name for k in ("pt-1", "pt-3", "zenit", "zhukov", "ak", "saiga")):
            icon = "p_pt3"
        elif any(k in name for k in ("pad", "buttpad", "gp-25")):
            icon = "p_gp25"
        else:
            icon = "p_moe_stock"
    elif cat == "handguard":
        if any(k in name for k in ("mp-133", "mp-153", "mp-155", "m590", "benelli")):
            icon = "p_mp133_forestock"
        elif any(k in name for k in ("m870", "saiga-12", "sok-12")):
            icon = "p_m870_moe"
        elif "sks" in name or "tapco" in name:
            icon = "p_tapco_sks"
        elif any(k in name for k in ("b-10", "b-11", "b-30", "zenit", "ak", "vs-24")):
            icon = "p_b10m"
        else:
            icon = "p_urx31"
    elif cat == "barrel":
        if any(k in name for k in ("12ga", "12/70", "mp-133", "mp-153", "mp-155", "m870", "m590", "benelli", "aa-12", "saiga-12")):
            icon = "p_mp133_forestock"
        elif re.search(r"\bak\b|\bak-|5\.45x39|7\.62x39|rpk|svd", name):
            icon = "p_b10m"
        else:
            icon = "p_urx31"
    elif cat == "magazine":
        if "d-60" in name or ("60-round" in name and "5.56" in name):
            icon = "p_pmag_d60"
        elif any(k in name for k in ("drum", "60-round", "75-round", "95-round", "100-round", "50-round")):
            icon = "p_x5_drum"
        elif any(k in name for k in ("12ga", "12/70", "mp-133", "mp-153", "m870", "saiga-12", "sok-12")):
            icon = "p_mp133_forestock"
        elif any(k in name for k in ("5.45", "7.62x39", "6l2", "6l3", "ak", "rpk")):
            icon = "p_6l31"
        else:
            icon = "p_sr3m_mag"
    elif cat == "tactical":
        if any(k in name for k in ("xc1", "compact", "x400")):
            icon = "p_xc1"
        elif any(k in name for k in ("ncstar", "blue", "laser", "tbl", "ls321", "dbal", "perst")):
            icon = "p_ncstar_laser"
        else:
            icon = "p_klesch2p"
    else:
        icon = "p_urx31"

    _WIKI_ICON_CACHE[part_id] = icon
    return icon


def get_attachment_image_key(part_id: str) -> str:
    """Retorna la clave de imagen del archivo PNG correspondiente en cache/weapons/."""
    if not part_id or part_id == "none":
        return "none"
    if part_id in ATTACHMENT_IMAGE_KEYS:
        return ATTACHMENT_IMAGE_KEYS[part_id]
    if part_id.startswith("wiki_") or part_id in ATTACHMENTS_CATALOG:
        return _resolve_wiki_icon_key(part_id)
    return part_id


def _is_wiki_part_compatible(slot_name: str, part: Dict[str, Any], weapon: Dict[str, Any]) -> bool:
    """Matching estricto por plataforma, familia, montura y calibre para el catálogo completo de la Wiki."""
    name = (part.get("name") or "").lower()
    wid = (weapon.get("id") or "").lower()
    cal = (weapon.get("caliber") or "").lower()
    cat = weapon.get("category") or ""
    cal_tag = _weapon_caliber_tag(cal)

    # Empuñaduras frontales y dispositivos tácticos son universales (excepto pistolas)
    if slot_name == "foregrip":
        return cat != "Pistolas"

    if slot_name == "optic":
        is_dovetail = bool(_DOVETAIL_OPTIC_RE.search(name))
        if is_dovetail:
            return wid in DOVETAIL_WEAPONS
        if cat == "Pistolas":
            return any(k in name for k in ("rmr", "deltapoint", "fastfire", "romeo0", "pk-06", "micro", "acro", "reflex"))
        return True

    if slot_name == "tactical":
        if cat == "Pistolas":
            return any(k in name for k in ("x400", "xc1", "baldr", "gtl", "tbl", "klesch", "laser", "flashlight"))
        return True

    part_owners = _extract_part_owners(name)
    part_cals = _extract_part_calibers(name)
    accepted_owners = _weapon_accepted_owners(wid, cat, cal_tag, slot_name)

    # Regla estricta de calibre para ranuras sensibles al cartucho
    if slot_name in {"barrel", "muzzle", "magazine"}:
        if not _are_calibers_compatible(cal_tag, part_cals, slot_name):
            return False

    # Si la pieza declara un propietario explícito de plataforma/arma, exigir coincidencia
    if part_owners:
        return bool(part_owners & accepted_owners)

    # Piezas genéricas sin plataforma explícita
    is_shotgun = cat == "Escopetas"
    is_ar15_grip_stock = wid in {
        "m4a1", "hk416", "tx15", "adar", "mcx300", "spear",
        "sr25", "rsass", "g28", "scar_l", "scar_h", "mk47", "rd704", "mpx", "stm9",
    }

    if slot_name == "muzzle":
        if is_shotgun:
            return cal_tag == "12ga" and any(k in name for k in ("12g", "12/70", "salvo", "choke", "gk-02", "monster claw"))
        if cal_tag == "5.56":
            return any(k in name for k in ("5.56", "saker", "rc2", "nt-4", "wave", "kac qdss", "surefire", "mini monster", "warcomp", "thunder beast"))
        if cal_tag in {"7.62x51", "6.8x51"}:
            return any(k in name for k in ("7.62x51", "6.8x51", "prs", "qdc", "slx", "hx-qd", "wave", "thunder beast", "ultra 5", "lantac", "aac", "srd762", "gemtech one"))
        if cal_tag == "5.45":
            return any(k in name for k in ("5.45", "dtk", "pbs", "tgp-a", "rotor", "waff"))
        if cal_tag in {"7.62x39", ".366"}:
            return any(k in name for k in ("7.62x39", ".366", "pbs-1", "rotor", "lantac", "dynacomp", "dtk"))
        if cal_tag in {"9x19", ".45"}:
            return any(k in name for k in ("osprey", "omega 45", "srd9", "illusion", "alpha 9")) and bool(part_cals)
        return False

    if slot_name == "pistol_grip":
        if is_ar15_grip_stock:
            return any(k in name for k in ("ar-15", "magpul", "stark", "hogue", "daniel defense", "b5", "ergo", "tactical dynamics", "aeroknox", "gral"))
        return False

    if slot_name == "stock":
        if is_ar15_grip_stock:
            return any(k in name for k in ("magpul", "vltor", "b5", "daniel defense", "fab defense", "mft", "buffer tube", "colt", "prs", "ubr", "moe", "ctr", "sopmod"))
        return False

    if slot_name == "handguard":
        if wid in {"m4a1", "tx15", "adar"}:
            return any(k in name for k in ("mk16", "ris ii", "lvoa", "sai", "kac urx", "magpul moe sl", "daniel defense", "noveske", "stngr", "geissele"))
        return False

    return False


def _is_part_compatible(slot_name: str, part_id: str, weapon: Dict[str, Any]) -> bool:
    """Determina si un accesorio es compatible con la plataforma y calibre del arma dada."""
    wid = weapon.get("id", "")
    cal = weapon.get("caliber", "").lower()
    cat = weapon.get("category", "")
    cal_tag = _weapon_caliber_tag(cal)

    # Cualquier pieza ya usada en default_slots o presets propios del arma siempre es válida
    own_parts = set(weapon.get("default_slots", {}).values())
    for preset in (weapon.get("presets") or {}).values():
        own_parts.update(preset.values())
    if part_id in own_parts:
        return True

    if part_id.startswith("wiki_"):
        part_obj = ATTACHMENTS_CATALOG.get(part_id)
        if not part_obj:
            return False
        return _is_wiki_part_compatible(slot_name, part_obj, weapon)

    # Rieles universales (empuñaduras, ópticas y láseres/linternas)
    if slot_name == "foregrip":
        return cat != "Pistolas"
    if slot_name == "optic":
        if cat == "Pistolas":
            return part_id in {"optic_trijicon_rmr", "optic_pk06", "optic_aimpoint_t1"}
        if part_id == "optic_okp7":
            # OKP-7 tiene variante riel/dovetail
            return True
        return True
    if slot_name == "tactical":
        if cat == "Pistolas":
            return part_id in {"tac_surefire_xc1", "tac_surefire_x400", "tac_olight_baldr_pro", "tac_ncstar_blue", "tac_steiner_lastac"}
        return True

    # Clasificación por plataforma
    is_shotgun = cat == "Escopetas"
    is_pistol = cat == "Pistolas"
    is_bolt = cat == "Francotirador (Bolt)"
    is_smg = cat == "Subfusiles (SMG)"
    is_ak = wid.startswith(("ak", "rpk", "sag", "vpo136", "vpo209", "sks")) and wid != "ak50"
    is_ar15 = wid in {"m4a1", "hk416", "tx15", "adar"}
    is_762_nato = cal_tag in {"7.62x51", "6.8x51"}
    is_556 = cal_tag == "5.56"

    if slot_name == "barrel":
        if wid in {"mp133", "mp153", "mp155"}:
            return part_id.startswith("barrel_mp133")
        if is_shotgun:
            return False
        if wid in {"ak74n", "ak74m", "ak12", "rpk16"}:
            return part_id.startswith("barrel_ak")
        if wid in {"mk47", "rd704"}:
            return part_id.startswith("barrel_mk47")
        if wid == "spear":
            return part_id.startswith("barrel_spear")
        if wid == "dvl10":
            return part_id.startswith("barrel_dvl")
        if wid == "sa58":
            return part_id.startswith("barrel_sa58")
        if is_ar15 and wid != "hk416":
            return part_id.startswith("barrel_m4")
        if wid == "vector45":
            return part_id.startswith("barrel_vector")
        return False

    if slot_name == "muzzle":
        if is_shotgun:
            return cal_tag == "12ga" and part_id.startswith("muzzle_mp133")
        if is_pistol or is_smg:
            if cal_tag == ".45":
                return part_id == "muzzle_vector_silencer"
            if cal_tag == "9x19":
                return part_id == "muzzle_osprey9"
            return False
        if is_762_nato:
            return part_id in {"muzzle_spear_slx", "muzzle_sa58_prs", "muzzle_kac_qdc_762"}
        if cal_tag == "7.62x39":
            return part_id in {"muzzle_ak_dtk1", "muzzle_zenit_dtk4m", "muzzle_mk47_brake"}
        if cal_tag == "5.45":
            return part_id.startswith("muzzle_ak")
        if is_556:
            return part_id.startswith("muzzle_m4") or part_id in {"muzzle_surefire_rc2", "muzzle_saker_asr"}
        return False

    if slot_name == "handguard":
        if wid in {"mp133", "mp153", "mp155"}:
            return part_id.startswith("hg_mp133")
        if is_shotgun:
            return False
        if is_ak or wid in {"pp19", "saiga9"}:
            return part_id.startswith("hg_ak")
        if wid in {"mk47", "rd704"}:
            return part_id in {"hg_mk47_std", "hg_ak_b10m", "hg_ak_b30"}
        if wid == "spear":
            return part_id == "hg_spear_std"
        if wid == "sa58":
            return part_id == "hg_sa58_quad"
        if wid in {"m4a1", "tx15", "adar"}:
            return part_id.startswith("hg_m4")
        return False

    if slot_name == "pistol_grip":
        if wid in {"mp133", "mp153", "mp155"}:
            return part_id == "pg_mp133_pistol"
        if is_shotgun:
            return False
        if is_ak or wid in {"pp19", "saiga9", "saiga12", "pkm", "pkp"}:
            return part_id.startswith("pg_ak")
        if is_bolt and wid != "dvl10":
            return False
        if is_ar15 or is_762_nato or wid in {"mk47", "rd704", "mpx", "stm9", "mcx300", "scar_l", "scar_h", "dvl10"}:
            return part_id.startswith("pg_") and not part_id.startswith(("pg_ak", "pg_mp133"))
        return False

    if slot_name == "stock":
        if wid in {"mp133", "mp153", "mp155"}:
            return part_id.startswith("stock_mp133")
        if is_shotgun:
            return False
        if wid == "dvl10":
            return part_id == "stock_dvl_folding"
        if is_bolt:
            return False
        if wid == "vector45":
            return part_id == "stock_vector_std"
        if is_ak or wid in {"pp19", "saiga9", "saiga12", "sr3m", "9a91", "vsk94"}:
            return part_id.startswith("stock_ak") or (wid in {"ak12", "rpk16"} and part_id.startswith(("stock_colt", "stock_magpul", "stock_sopmod", "stock_moe")))
        if is_ar15 or is_762_nato or wid in {"mk47", "rd704", "mpx", "stm9", "mcx300", "scar_h"}:
            return part_id.startswith(("stock_colt", "stock_magpul", "stock_sopmod", "stock_moe"))
        return False

    if slot_name == "magazine":
        if wid in {"mp133", "mp153", "mp155"}:
            return part_id.startswith("mag_mp133")
        if is_shotgun:
            return False
        if wid == "vector45":
            return part_id == "mag_vector_30"
        if wid == "dvl10":
            return part_id == "mag_dvl_10"
        if wid == "spear":
            return part_id.startswith("mag_spear")
        if wid == "sa58":
            return part_id in {"mag_sa58_20", "mag_sa58_30"}
        if wid == "hk_g3_sef":
            return part_id in {"mag_sa58_20", "mag_sa58_30"}
        if wid == "hk_417a2":
            return part_id in {"mag_spear_20", "mag_sa58_20"}
        if is_ak and cal_tag == "5.45":
            return part_id.startswith("mag_ak")
        if is_556 and wid in {"m4a1", "hk416", "tx15", "adar", "scar_l", "mdr_556", "famas_g2"}:
            return part_id in {"mag_stanag_30", "mag_pmag_30", "mag_pmag_d60"}
        return False

    return False


def get_available_attachments_for_slot(slot_name: str, weapon_id: str) -> List[Dict[str, Any]]:
    """
    Retorna la lista ordenada de accesorios compatibles para una ranura específica y arma (cacheada en O(1)).
    Siempre incluye la opción 'none' al inicio para permitir desmontar piezas secundarias.
    """
    cache_key = (weapon_id, slot_name)
    cached = _COMPAT_CACHE.get(cache_key)
    if cached is not None:
        return list(cached)

    weapon = MODDABLE_WEAPONS.get(weapon_id, {})
    res = [ATTACHMENTS_CATALOG["none"]]
    for item in ATTACHMENTS_CATALOG.values():
        if item["id"] == "none":
            continue
        if item.get("category") != slot_name:
            continue
        if not weapon or _is_part_compatible(slot_name, item["id"], weapon):
            res.append(item)
    _COMPAT_CACHE[cache_key] = res
    return list(res)
