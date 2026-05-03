from enum import Enum
from config import TILE_CONFIG


class TileType(Enum):
    EMPTY = 'empty'
    HOUSE = 'house'
    FACTORY = 'factory'
    PARK = 'park'


class Tile:
    def __init__(self, tile_type: TileType = TileType.EMPTY):
        self.type = tile_type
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

    def get_gold_per_second(self, bonus_multiplier: float = 1.0, has_park_neighbor: bool = False):
        if self.type != TileType.HOUSE:
            return 0
        
        base = self.config['base_gold_per_second']
        total = base * bonus_multiplier
        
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
