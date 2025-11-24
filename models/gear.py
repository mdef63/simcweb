"""
Gear models for SimulationCraft Web Interface
"""
from typing import Dict, List, Optional
import re


class GearItem:
    """
    Represents a single gear item
    """

    def __init__(self, slot: str, name: str, data: str, ilevel: int = 400):
        """
        Initialize gear item

        Args:
            slot (str): Equipment slot
            name (str): Item name
            data (str): Item data string
            ilevel (int): Item level
        """
        self.slot = slot
        self.name = name
        self.data = data
        self.ilevel = ilevel
        self.item_id = self._extract_item_id()

    def _extract_item_id(self) -> Optional[str]:
        """Extract item ID from data"""
        id_match = re.search(r'id=(\d+)', self.data)
        return id_match.group(1) if id_match else None

    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'slot': self.slot,
            'name': self.name,
            'data': self.data,
            'ilevel': self.ilevel,
            'item_id': self.item_id
        }


class GearSet:
    """
    Represents a gear set with enhancements and replacements
    """

    # Enhancement ilevel bonuses (RaidBots style values)
    ILEVEL_BONUSES = {
        'upgrade': 15,
        'heroic': 30,
        'mythic': 35,
        'crafted': 10,
        'timewarped': 10,
        'vault': 20
    }

    # Maximum ilevel restrictions
    MAX_ILEVELS = {
        'head': 735,
        'neck': 735,
        'shoulder': 735,
        'back': 735,
        'chest': 735,
        'wrist': 735,
        'hands': 735,
        'waist': 735,
        'legs': 735,
        'feet': 735,
        'finger1': 735,
        'finger2': 735,
        'trinket1': 735,
        'trinket2': 735,
        'main_hand': 735,
        'off_hand': 735
    }

    def __init__(self, name: str, enhancements: Dict[str, str] = None,
                 replacements: Dict[str, str] = None, talents: str = ""):
        """
        Initialize gear set

        Args:
            name (str): Set name
            enhancements (Dict[str, str]): Slot to enhancement mapping
            replacements (Dict[str, str]): Slot to replacement data mapping
            talents (str): Talents string
        """
        self.name = name
        self.enhancements = enhancements or {}
        self.replacements = replacements or {}
        self.talents = talents

    def process_character_data(self, character_data: str) -> str:
        """
        Process character data and apply enhancements and item replacements

        Args:
            character_data (str): Original character data

        Returns:
            str: Processed character data
        """
        lines = character_data.split('\n')
        processed_lines = []

        # Process each line
        for line in lines:
            line = line.strip()
            if not line:
                processed_lines.append(line)
                continue

            # Process item lines (lines with = and item data)
            if '=' in line and not line.startswith(('#', 'level', 'race', 'role',
                                                 'professions', 'talents', 'spec',
                                                 'saved_loadouts')):
                # Extract item slot and data
                parts = line.split('=', 1)
                slot = parts[0].strip()
                item_data = parts[1].strip()

                # Apply item replacement if specified
                if slot in self.replacements and self.replacements[slot]:
                    # Use the replacement data directly
                    item_data = self.replacements[slot]

                # Apply ilevel bonus for this specific slot with restrictions
                if slot in self.enhancements and self.enhancements[slot] in self.ILEVEL_BONUSES:
                    ilevel_bonus = self.ILEVEL_BONUSES[self.enhancements[slot]]
                    max_ilevel = self.MAX_ILEVELS.get(slot, 735)

                    # Extract current ilevel from the item data
                    current_ilevel = self._extract_current_ilevel(item_data, slot)

                    # Calculate new ilevel with restrictions
                    new_ilevel = min(current_ilevel + ilevel_bonus, max_ilevel)

                    # Update ilevel in item data
                    item_data = self._update_ilevel(item_data, new_ilevel)

                processed_lines.append(f'{slot}={item_data}')
            elif line.startswith('talents=') and self.talents:
                # Update talents if provided
                processed_lines.append(f'talents={self.talents}')
            elif not (line.startswith('# Saved Loadout:') or line.startswith('# talents=')):
                processed_lines.append(line)

        return '\n'.join(processed_lines)

    def _extract_current_ilevel(self, item_data: str, slot: str) -> int:
        """Extract current ilevel from item data or use default"""
        # Try to extract ilevel from item data
        ilevel_match = re.search(r'ilevel=(\d+)', item_data)
        if ilevel_match:
            return int(ilevel_match.group(1))

        # Try to extract ilevel from bonus_id patterns (RaidBots style)
        bonus_match = re.search(r'bonus_id=([^,]+)', item_data)
        if bonus_match:
            # This is a simplified version - in real implementation you'd parse bonus IDs
            # For now, return default ilevel for the slot
            return self._get_default_ilevel_for_slot(slot)

        # Default ilevel
        return 400

    def _get_default_ilevel_for_slot(self, slot: str) -> int:
        """Get default ilevel for slot"""
        # This would be more sophisticated in a real implementation
        default_levels = {
            'head': 400, 'neck': 400, 'shoulder': 400, 'back': 400,
            'chest': 400, 'wrist': 400, 'hands': 400, 'waist': 400,
            'legs': 400, 'feet': 400, 'finger1': 400, 'finger2': 400,
            'trinket1': 400, 'trinket2': 400, 'main_hand': 400, 'off_hand': 400
        }
        return default_levels.get(slot, 400)

    def _update_ilevel(self, item_data: str, new_ilevel: int) -> str:
        """Update ilevel in item data"""
        # If ilevel already exists, replace it
        if 'ilevel=' in item_data:
            return re.sub(r'ilevel=(\d+)', f'ilevel={new_ilevel}', item_data)
        else:
            # Add ilevel to the end of item data
            if item_data.endswith(','):
                return f'{item_data}ilevel={new_ilevel}'
            elif ',' in item_data:
                return f'{item_data},ilevel={new_ilevel}'
            else:
                return f'{item_data},ilevel={new_ilevel}'
