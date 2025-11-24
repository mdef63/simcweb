"""
Configuration module for SimulationCraft Web Interface
"""
import os

# Application configuration
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
DEFAULT_TIMEOUT = 600  # 10 minutes
MAX_TIMEOUT = 1800  # Maximum 30 minutes

# SimulationCraft configuration
SIMC_PATH = os.environ.get('SIMC_PATH', r'C:\simc\simc.exe')

# Fight styles configuration
FIGHT_STYLES = [
    {"value": "Patchwerk", "label": "Patchwerk"},
    {"value": "HelterSkelter", "label": "HelterSkelter"},
    {"value": "Ultraxion", "label": "Ultraxion"},
    {"value": "LightMovement", "label": "Light Movement"},
    {"value": "HeavyMovement", "label": "Heavy Movement"},
    {"value": "Beastlord", "label": "Beastlord"},
    {"value": "Cleave", "label": "Cleave (2 targets)"},
    {"value": "DungeonSlice", "label": "Dungeon Slice (5 targets)"},
    {"value": "HecticAddCleave", "label": "Hectic Add Cleave"}
]

# Iteration options
ITERATION_OPTIONS = [
    {"value": "1000", "label": "1,000 (Quick)"},
    {"value": "5000", "label": "5,000 (Standard)"},
    {"value": "10000", "label": "10,000 (Accurate)"},
    {"value": "25000", "label": "25,000 (High)"},
    {"value": "50000", "label": "50,000 (Very High)"}
]

# Error options
ERROR_OPTIONS = [
    {"value": "1.0", "label": "100% (Very Rough)"},
    {"value": "0.5", "label": "50% (Rough)"},
    {"value": "0.2", "label": "20% (Standard)"},
    {"value": "0.1", "label": "10% (Accurate)"},
    {"value": "0.05", "label": "5% (Very Accurate)"},
    {"value": "0.01", "label": "1% (Ultra Accurate)"}
]

# Enhancement options (RaidBots style)
ENHANCEMENT_OPTIONS = [
    {"value": "none", "label": "No Enhancement"},
    {"value": "upgrade", "label": "Upgrade (+15 ilevel)"},
    {"value": "heroic", "label": "Heroic (+30 ilevel)"},
    {"value": "mythic", "label": "Mythic (+35 ilevel)"},
    {"value": "crafted", "label": "Crafted (+10 ilevel)"},
    {"value": "timewarped", "label": "Timewarped (+10 ilevel)"},
    {"value": "vault", "label": "Vault (+20 ilevel)"}
]

# Slot names mapping
SLOT_NAMES = {
    "head": "Head",
    "neck": "Neck",
    "shoulder": "Shoulder",
    "back": "Back",
    "chest": "Chest",
    "wrist": "Wrist",
    "hands": "Hands",
    "waist": "Waist",
    "legs": "Legs",
    "feet": "Feet",
    "finger1": "Finger 1",
    "finger2": "Finger 2",
    "trinket1": "Trinket 1",
    "trinket2": "Trinket 2",
    "main_hand": "Main Hand",
    "off_hand": "Off Hand"
}

# Class and spec mappings
CLASS_MAPPING = {
    "death_knight": "Death Knight",
    "demon_hunter": "Demon Hunter",
    "druid": "Druid",
    "hunter": "Hunter",
    "mage": "Mage",
    "monk": "Monk",
    "paladin": "Paladin",
    "priest": "Priest",
    "rogue": "Rogue",
    "shaman": "Shaman",
    "warlock": "Warlock",
    "warrior": "Warrior"
}

SPEC_MAPPING = {
    "blood": "Blood",
    "frost": "Frost",
    "unholy": "Unholy",
    "havoc": "Havoc",
    "vengeance": "Vengeance",
    "balance": "Balance",
    "feral": "Feral",
    "guardian": "Guardian",
    "restoration": "Restoration",
    "beast_mastery": "Beast Mastery",
    "marksmanship": "Marksmanship",
    "survival": "Survival",
    "arcane": "Arcane",
    "fire": "Fire",
    "frost_mage": "Frost",
    "brewmaster": "Brewmaster",
    "windwalker": "Windwalker",
    "mistweaver": "Mistweaver",
    "holy": "Holy",
    "protection": "Protection",
    "retribution": "Retribution",
    "discipline": "Discipline",
    "shadow": "Shadow",
    "assassination": "Assassination",
    "outlaw": "Outlaw",
    "subtlety": "Subtlety",
    "elemental": "Elemental",
    "enhancement": "Enhancement",
    "affliction": "Affliction",
    "demonology": "Demonology",
    "destruction": "Destruction",
    "arms": "Arms",
    "fury": "Fury"
}
