from typing import List, Tuple, Optional, Set, Dict
from tiles import Tile, TileType
from config import GRID_SIZE, ENVIRONMENT_CONFIG, CHAIN_CONFIG, TILE_CONFIG


class Grid:
    def __init__(self, size: int = GRID_SIZE):
        self.size = size
        self._grid: List[List[Tile]] = []
        self._environment_grid: List[List[int]] = []
        self._chain_groups: Dict[TileType, List[Set[Tuple[int, int]]]] = {}
        self._initialize_grid()

    def _initialize_grid(self):
        self._grid = []
        self._environment_grid = []
        self._chain_groups = {
            TileType.HOUSE: [],
            TileType.FACTORY: [],
            TileType.PARK: [],
        }
        initial_env = ENVIRONMENT_CONFIG['initial_environment']
        for _ in range(self.size):
            row = []
            env_row = []
            for _ in range(self.size):
                row.append(Tile(TileType.EMPTY))
                env_row.append(initial_env)
            self._grid.append(row)
            self._environment_grid.append(env_row)

    def is_valid_position(self, row: int, col: int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size

    def get_tile(self, row: int, col: int) -> Optional[Tile]:
        if not self.is_valid_position(row, col):
            return None
        return self._grid[row][col]

    def set_tile(self, row: int, col: int, tile: Tile) -> bool:
        if not self.is_valid_position(row, col):
            return False
        self._grid[row][col] = tile
        return True

    def can_place_tile(self, row: int, col: int, tile_type: TileType) -> Tuple[bool, str]:
        if not self.is_valid_position(row, col):
            return False, "位置无效"
        
        current_tile = self.get_tile(row, col)
        if not current_tile or not current_tile.is_empty:
            return False, "该位置已有建筑"
        
        if tile_type == TileType.FACTORY:
            if self._has_adjacent_park(row, col):
                return False, "工厂不能紧邻公园"
        
        if tile_type == TileType.PARK:
            if self._has_adjacent_factory(row, col):
                return False, "公园不能紧邻工厂"
        
        return True, ""

    def _get_adjacent_positions(self, row: int, col: int) -> List[Tuple[int, int]]:
        adjacent = []
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if self.is_valid_position(nr, nc):
                adjacent.append((nr, nc))
        return adjacent

    def get_adjacent_tiles(self, row: int, col: int) -> List[Tile]:
        tiles = []
        for nr, nc in self._get_adjacent_positions(row, col):
            tile = self.get_tile(nr, nc)
            if tile:
                tiles.append(tile)
        return tiles

    def _has_adjacent_type(self, row: int, col: int, tile_type: TileType) -> bool:
        for tile in self.get_adjacent_tiles(row, col):
            if tile.type == tile_type:
                return True
        return False

    def _has_adjacent_park(self, row: int, col: int) -> bool:
        return self._has_adjacent_type(row, col, TileType.PARK)

    def _has_adjacent_factory(self, row: int, col: int) -> bool:
        return self._has_adjacent_type(row, col, TileType.FACTORY)

    def has_park_neighbor(self, row: int, col: int) -> bool:
        return self._has_adjacent_park(row, col)

    def count_tiles_by_type(self, tile_type: TileType) -> int:
        count = 0
        for row in range(self.size):
            for col in range(self.size):
                tile = self.get_tile(row, col)
                if tile and tile.type == tile_type:
                    count += 1
        return count

    def get_all_tiles(self) -> List[Tuple[int, int, Tile]]:
        tiles = []
        for row in range(self.size):
            for col in range(self.size):
                tile = self.get_tile(row, col)
                if tile:
                    tiles.append((row, col, tile))
        return tiles

    def get_environment(self, row: int, col: int) -> Optional[int]:
        if not self.is_valid_position(row, col):
            return None
        return self._environment_grid[row][col]

    def _clamp_environment(self, value: int) -> int:
        min_env = ENVIRONMENT_CONFIG['min_environment']
        max_env = ENVIRONMENT_CONFIG['max_environment']
        return max(min_env, min(max_env, value))

    def _set_environment(self, row: int, col: int, value: int) -> bool:
        if not self.is_valid_position(row, col):
            return False
        self._environment_grid[row][col] = self._clamp_environment(value)
        return True

    def _modify_environment(self, row: int, col: int, delta: int) -> bool:
        if not self.is_valid_position(row, col):
            return False
        current = self._environment_grid[row][col]
        self._environment_grid[row][col] = self._clamp_environment(current + delta)
        return True

    def _update_adjacent_environments(self, row: int, col: int, tile_type: TileType):
        from tiles import TileType
        from config import TILE_CONFIG
        
        if tile_type == TileType.FACTORY:
            impact = TILE_CONFIG['factory']['environment_impact']
            for nr, nc in self._get_adjacent_positions(row, col):
                self._modify_environment(nr, nc, impact)
        
        elif tile_type == TileType.PARK:
            impact = TILE_CONFIG['park']['environment_boost']
            for nr, nc in self._get_adjacent_positions(row, col):
                self._modify_environment(nr, nc, impact)

    def set_tile_with_environment_update(self, row: int, col: int, tile: Tile) -> bool:
        if not self.is_valid_position(row, col):
            return False
        
        if not self._grid[row][col].is_empty:
            return False
        
        self._grid[row][col] = tile
        
        self._update_adjacent_environments(row, col, tile.type)
        
        return True

    def calculate_total_production_bonus(self, tech_pollution_reduction: float = 0.0) -> float:
        total_bonus = 0.0
        for row, col, tile in self.get_all_tiles():
            if tile.type == TileType.FACTORY:
                base_bonus = tile.get_production_bonus()
                level_mult = tile.get_level_multiplier()
                chain_bonus = self.get_factory_chain_bonus_at(row, col)
                total_bonus += base_bonus * level_mult * (1 + chain_bonus)
        return total_bonus
    
    def _find_connected_group(self, start_row: int, start_col: int, tile_type: TileType, 
                              visited: Set[Tuple[int, int]]) -> Set[Tuple[int, int]]:
        group = set()
        queue = [(start_row, start_col)]
        visited.add((start_row, start_col))
        group.add((start_row, start_col))
        
        while queue:
            row, col = queue.pop(0)
            for nr, nc in self._get_adjacent_positions(row, col):
                if (nr, nc) not in visited:
                    tile = self.get_tile(nr, nc)
                    if tile and tile.type == tile_type:
                        visited.add((nr, nc))
                        group.add((nr, nc))
                        queue.append((nr, nc))
        
        return group
    
    def update_chain_groups(self):
        for tile_type in [TileType.HOUSE, TileType.FACTORY, TileType.PARK]:
            self._chain_groups[tile_type] = []
            visited = set()
            
            for row in range(self.size):
                for col in range(self.size):
                    if (row, col) not in visited:
                        tile = self.get_tile(row, col)
                        if tile and tile.type == tile_type:
                            group = self._find_connected_group(row, col, tile_type, visited)
                            if len(group) >= CHAIN_CONFIG['min_chain_length']:
                                self._chain_groups[tile_type].append(group)
    
    def get_chain_group_at(self, row: int, col: int, tile_type: TileType) -> Optional[Set[Tuple[int, int]]]:
        for group in self._chain_groups.get(tile_type, []):
            if (row, col) in group:
                return group
        return None
    
    def get_chain_length_at(self, row: int, col: int, tile_type: TileType) -> int:
        group = self.get_chain_group_at(row, col, tile_type)
        return len(group) if group else 1
    
    def get_house_chain_bonus_at(self, row: int, col: int) -> float:
        chain_length = self.get_chain_length_at(row, col, TileType.HOUSE)
        if chain_length >= CHAIN_CONFIG['min_chain_length']:
            additional = chain_length - 1
            return additional * CHAIN_CONFIG['house_chain_bonus_per']
        return 0.0
    
    def get_factory_chain_bonus_at(self, row: int, col: int) -> float:
        chain_length = self.get_chain_length_at(row, col, TileType.FACTORY)
        if chain_length >= CHAIN_CONFIG['min_chain_length']:
            additional = chain_length - 1
            return additional * CHAIN_CONFIG['factory_chain_production_bonus']
        return 0.0
    
    def get_factory_chain_env_penalty_at(self, row: int, col: int) -> int:
        chain_length = self.get_chain_length_at(row, col, TileType.FACTORY)
        if chain_length >= CHAIN_CONFIG['min_chain_length']:
            additional = chain_length - 1
            return additional * CHAIN_CONFIG['factory_chain_env_penalty']
        return 0
    
    def has_house_park_adjacency(self, row: int, col: int) -> bool:
        tile = self.get_tile(row, col)
        if not tile:
            return False
        
        if tile.type == TileType.HOUSE:
            return self._has_adjacent_type(row, col, TileType.PARK)
        elif tile.type == TileType.PARK:
            return self._has_adjacent_type(row, col, TileType.HOUSE)
        return False
    
    def get_all_chained_tiles(self) -> Set[Tuple[int, int]]:
        chained = set()
        for tile_type, groups in self._chain_groups.items():
            for group in groups:
                chained.update(group)
        return chained
    
    def is_in_chain(self, row: int, col: int) -> bool:
        tile = self.get_tile(row, col)
        if not tile or tile.type == TileType.EMPTY:
            return False
        group = self.get_chain_group_at(row, col, tile.type)
        return group is not None
