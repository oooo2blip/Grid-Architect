from typing import List, Tuple, Optional
from tiles import Tile, TileType
from config import GRID_SIZE, ENVIRONMENT_CONFIG


class Grid:
    def __init__(self, size: int = GRID_SIZE):
        self.size = size
        self._grid: List[List[Tile]] = []
        self._environment_grid: List[List[int]] = []
        self._initialize_grid()

    def _initialize_grid(self):
        self._grid = []
        self._environment_grid = []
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

    def calculate_total_production_bonus(self) -> float:
        total_bonus = 0.0
        for row, col, tile in self.get_all_tiles():
            total_bonus += tile.get_production_bonus()
        return total_bonus
