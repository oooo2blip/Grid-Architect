from typing import List, Tuple, Optional
from tiles import Tile, TileType
from config import GRID_SIZE


class Grid:
    def __init__(self, size: int = GRID_SIZE):
        self.size = size
        self._grid: List[List[Tile]] = []
        self._initialize_grid()

    def _initialize_grid(self):
        self._grid = []
        for _ in range(self.size):
            row = []
            for _ in range(self.size):
                row.append(Tile(TileType.EMPTY))
            self._grid.append(row)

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

    def calculate_total_production_bonus(self) -> float:
        total_bonus = 0.0
        for row, col, tile in self.get_all_tiles():
            total_bonus += tile.get_production_bonus()
        return total_bonus

    def calculate_total_environment_impact(self) -> int:
        total_impact = 0
        for row, col, tile in self.get_all_tiles():
            total_impact += tile.get_environment_impact()
        return total_impact
