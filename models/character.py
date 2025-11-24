"""
Character model for SimulationCraft Web Interface
"""
import re
from typing import List, Dict, Optional
from .gear import GearItem


class Character:
    """
    Represents a World of Warcraft character with gear and talents
    """

    # Class and spec mappings
    CLASS_MAPPING = {
        "death_knight": "Рыцарь смерти",
        "demon_hunter": "Охотник на демонов",
        "druid": "Друид",
        "hunter": "Охотник",
        "mage": "Маг",
        "monk": "Монах",
        "paladin": "Паладин",
        "priest": "Жрец",
        "rogue": "Разбойник",
        "shaman": "Шаман",
        "warlock": "Чернокнижник",
        "warrior": "Воин"
    }

    SPEC_MAPPING = {
        "blood": "Кровь",
        "frost": "Лед",
        "unholy": "Нечестивость",
        "havoc": "Опустошитель",
        "vengeance": "Отмщение",
        "balance": "Баланс",
        "feral": "Сила зверя",
        "guardian": "Страж",
        "restoration": "Исцеление",
        "beast_mastery": "Повелитель зверей",
        "marksmanship": "Стрельба",
        "survival": "Выживание",
        "arcane": "Тайная магия",
        "fire": "Огонь",
        "frost_mage": "Лед (маг)",
        "brewmaster": "Хмелевар",
        "windwalker": "Танцующий с ветром",
        "mistweaver": "Ткач туманов",
        "holy": "Свет",
        "protection": "Защита",
        "retribution": "Воздаяние",
        "discipline": "Послушание",
        "shadow": "Тьма",
        "assassination": "Ликвидация",
        "outlaw": "Головорез",
        "subtlety": "Скрытность",
        "elemental": "Стихии",
        "enhancement": "Совершенствование",
        "affliction": "Колдовство",
        "demonology": "Демонология",
        "destruction": "Разрушение",
        "arms": "Оружие",
        "fury": "Неистовство"
    }

    def __init__(self, character_data: str):
        """
        Initialize character from raw character data

        Args:
            character_data (str): Raw character data string
        """
        self.character_data = character_data
        self.name = self._extract_name()
        self.class_name = self._extract_class()
        self.spec = self._extract_spec()
        self.talents = self._extract_talents()
        self.items = self._extract_items()
        self.loadouts = self._extract_loadouts()
        self.bag_items = self._extract_bag_items()

    def _extract_name(self) -> str:
        """Extract character name from data"""
        lines = self.character_data.split('\n')
        for line in lines:
            if line.startswith(('demonhunter=', 'death_knight=', 'druid=', 'hunter=',
                                'mage=', 'monk=', 'paladin=', 'priest=', 'rogue=',
                                'shaman=', 'warlock=', 'warrior=')):
                return line.split('=')[1].strip('"')
        return "Unknown"

    def _extract_class(self) -> str:
        """Extract character class from data"""
        lines = self.character_data.split('\n')
        for line in lines:
            if '=' in line and not line.startswith(('#', 'level', 'race', 'role',
                                                    'professions', 'talents', 'spec')):
                class_key = line.split('=')[0].strip()
                if class_key in self.CLASS_MAPPING:
                    return self.CLASS_MAPPING[class_key]
        return "Unknown"

    def _extract_spec(self) -> str:
        """Extract character spec from data"""
        lines = self.character_data.split('\n')
        for line in lines:
            if line.startswith('spec='):
                spec_key = line.split('=')[1].strip()
                return self.SPEC_MAPPING.get(spec_key, spec_key)
        return "Unknown"

    def _extract_talents(self) -> str:
        """Extract talents from character data"""
        lines = self.character_data.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('talents='):
                return line.split('=', 1)[1].strip()
        return ""

    def _extract_items(self) -> List[GearItem]:
        """Extract equipped items from character data"""
        from config import SLOT_NAMES
        lines = self.character_data.split('\n')
        items = []

        for i, line in enumerate(lines):
            line = line.strip()
            if '=' in line and not line.startswith(('#', 'level', 'race', 'role',
                                                    'professions', 'talents', 'spec')):
                parts = line.split('=', 1)
                slot = parts[0].strip()
                item_data = parts[1].strip()

                # Only include items with IDs
                if 'id=' in item_data:
                    item_name = SLOT_NAMES.get(slot, slot)
                    # Extract ilevel from comment line above
                    ilevel = 400  # default
                    if i > 0:
                        comment_line = lines[i - 1].strip()
                        if comment_line.startswith('#') and '(' in comment_line and ')' in comment_line:
                            # Extract ilevel from comment like "(730)"
                            ilevel_match = re.search(r'\((\d+)\)', comment_line)
                            if ilevel_match:
                                ilevel = int(ilevel_match.group(1))

                    items.append(GearItem(slot, item_name, item_data, ilevel))

        return items

    def _extract_loadouts(self) -> List[Dict[str, str]]:
        """Extract saved loadouts from character data"""
        lines = self.character_data.split('\n')
        loadouts = []
        current_name = None

        for line in lines:
            line = line.strip()
            if line.startswith('# Saved Loadout:'):
                # Extract loadout name
                current_name = line.replace('# Saved Loadout:', '').strip()
            elif line.startswith('# talents=') and current_name:
                # Extract talents for the loadout
                talents = line.replace('# talents=', '').strip()
                loadouts.append({
                    'name': current_name,
                    'talents': talents
                })
                current_name = None

        return loadouts

    def _extract_bag_items(self) -> Dict[str, List[Dict]]:
        """Extract items from bags section"""
        from config import SLOT_NAMES
        lines = self.character_data.split('\n')
        bag_items = {slot: [] for slot in SLOT_NAMES.keys()}

        in_bags_section = False
        current_item_name = ""
        current_item_ilevel = 0

        i = 0
        while i < len(lines):
            line = lines[i].strip()
            i += 1

            # Check if we're entering the bags section
            if line == '### Gear from Bags':
                in_bags_section = True
                continue

            # Check if we're leaving the bags section
            if line.startswith('###') and line != '### Gear from Bags' and in_bags_section:
                in_bags_section = False
                continue

            # Process lines only if we're in the bags section
            if in_bags_section:
                # Line with item name and ilevel: "# Шепчущая маска (701)"
                if line.startswith('# ') and '(' in line and ')' in line and not '=' in line:
                    # Extract item name and ilevel
                    name_match = re.search(r'# (.+?) \((\d+)\)', line)
                    if name_match:
                        current_item_name = name_match.group(1)
                        current_item_ilevel = int(name_match.group(2))

                # Line with item data: "# head=,id=221163,bonus_id=12352/10390/6652/12921/12239/10383/3193/10255"
                elif line.startswith('# ') and '=' in line and not line.startswith('# #'):
                    # Extract slot and item data
                    item_line = line[2:]  # Remove "# " prefix
                    if '=' in item_line:
                        parts = item_line.split('=', 1)
                        slot = parts[0].strip()
                        item_data = parts[1].strip()

                        # Only include items with IDs
                        if 'id=' in item_data and slot in bag_items:
                            # Extract item ID
                            id_match = re.search(r'id=(\d+)', item_data)
                            if id_match:
                                item_id = id_match.group(1)
                                bag_items[slot].append({
                                    'name': current_item_name,
                                    'id': item_id,
                                    'data': item_data,
                                    'ilevel': current_item_ilevel
                                })

        return bag_items
