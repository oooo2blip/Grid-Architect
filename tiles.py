from enum import Enum
from config import TILE_CONFIG


class TileType(Enum):
    EMPTY = 'empty'
    HOUSE = 'house'
    FACTORY = 'factory'
    PARK = 'park'


class Tile:
    def __init__(self, tile_type: TileType = TileType.EMPTY, level: int = 1):
        self.type = tile_type
        self.level = level if tile_type != TileType.EMPTY else 0
        self.config = self._get_config()

    def _get_config(self):
        if self.type == TileType.EMPTY:
            return None
        return TILE_CONFIG.get(self.type.value, None)

    @property
    def is_empty(self):
        return self.type == TileType.EMPTY

    @property
    def name(self):
        if self.config:
            return self.config['name']
        return '空地'

    @property
    def color(self):
        if self.config:
            return self.config['color']
        from config import COLORS
        return COLORS['cell_empty']

    @property
    def cost(self):
        if self.config:
            return self.config['cost']
        return 0

    def get_description(self):
        if self.config:
            return self.config['description']
        return '可放置建筑'

    def get_upgrade_cost(self) -> int:
        if self.type == TileType.EMPTY or self.level >= 3:
            return 0
        return self.config['upgrade_cost'][self.level]
    
    def can_upgrade(self) -> bool:
        return self.type != TileType.EMPTY and self.level < 3
    
    def upgrade(self) -> bool:
        if not self.can_upgrade():
            return False
        self.level += 1
        return True
    
    def get_level_multiplier(self) -> float:
        if self.type == TileType.HOUSE:
            return self.config['upgrade_multiplier'][self.level - 1]
        elif self.type == TileType.FACTORY:
            return self.config['upgrade_production_multiplier'][self.level - 1]
        elif self.type == TileType.PARK:
            return self.config['upgrade_environment_multiplier'][self.level - 1]
        return 1.0
    
    def get_park_range(self) -> int:
        if self.type == TileType.PARK:
            return self.config['upgrade_range'][self.level - 1]
        return 1
    
    def get_maintenance_cost(self) -> int:
        if self.type == TileType.EMPTY:
            return 0
        return self.config['maintenance_cost']
    
    def get_gold_per_second(self, bonus_multiplier: float = 1.0, has_park_neighbor: bool = False, 
                            chain_bonus: float = 1.0, event_multiplier: float = 1.0, tech_bonus: float = 1.0):
        if self.type != TileType.HOUSE:
            return 0
        
        base = self.config['base_gold_per_second']
        level_mult = self.get_level_multiplier()
        total = base * level_mult * bonus_multiplier * chain_bonus * event_multiplier * tech_bonus
        
        if has_park_neighbor:
            total *= (1 + TILE_CONFIG['park']['neighbor_house_bonus'])
        
        return total

    def get_environment_impact(self):
        if self.type == TileType.FACTORY:
            return self.config['environment_impact']
        elif self.type == TileType.PARK:
            return self.config['environment_boost']
        return 0

    def get_production_bonus(self):
        if self.type == TileType.FACTORY:
            return self.config['production_bonus']
        return 0
