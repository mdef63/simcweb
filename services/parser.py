"""
Character data parsing service for SimulationCraft Web Interface
"""
import re
from typing import Dict, List
from models.character import Character
from models.gear import GearItem


class CharacterParser:
    """
    Service for parsing character data and extracting items, talents, etc.
    """

    @staticmethod
    def parse_character_data(character_data: str) -> Character:
        """
        Parse character data and return Character object

        Args:
            character_data (str): Raw character data

        Returns:
            Character: Parsed character object
        """
        return Character(character_data)

    @staticmethod
    def extract_items(character_data: str) -> List[Dict]:
        """
        Extract items from character data with ilevel from comments

        Args:
            character_data (str): Raw character data

        Returns:
            List[Dict]: List of item dictionaries
        """
        from config import SLOT_NAMES
        lines = character_data.split('\n')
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

                    items.append({
                        'slot': slot,
                        'name': item_name,
                        'data': item_data,
                        'ilevel': ilevel
                    })

        return items

    @staticmethod
    def extract_talents(character_data: str) -> str:
        """
        Extract talents from character data

        Args:
            character_data (str): Raw character data

        Returns:
            str: Talents string
        """
        lines = character_data.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('talents='):
                return line.split('=', 1)[1].strip()
        return ""

    @staticmethod
    def extract_loadouts(character_data: str) -> List[Dict[str, str]]:
        """
        Extract saved loadouts from character data

        Args:
            character_data (str): Raw character data

        Returns:
            List[Dict[str, str]]: List of loadout dictionaries
        """
        lines = character_data.split('\n')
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

    @staticmethod
    def extract_bag_items(character_data: str) -> Dict[str, List[Dict]]:
        """
        Extract items from bags section

        Args:
            character_data (str): Raw character data

        Returns:
            Dict[str, List[Dict]]: Bag items by slot
        """
        from config import SLOT_NAMES
        lines = character_data.split('\n')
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
