import pygame
from typing import Tuple, Optional
from grid import Grid
from tiles import Tile, TileType
from config import (
    GRID_SIZE, INITIAL_GOLD, TILE_CONFIG, 
    ENVIRONMENT_CONFIG
)


class Game:
    def __init__(self):
        self.grid = Grid(GRID_SIZE)
        self.gold = INITIAL_GOLD
        self.tick_count = 0
        self.selected_tile_type: Optional[TileType] = TileType.HOUSE
        self.message: Optional[str] = None
        self.message_timer = 0

    def get_tile_cost(self, tile_type: TileType) -> int:
        if tile_type == TileType.EMPTY:
            return 0
        config = TILE_CONFIG.get(tile_type.value)
        if config:
            return config['cost']
        return 0

    def can_afford(self, tile_type: TileType) -> bool:
        cost = self.get_tile_cost(tile_type)
        return self.gold >= cost

    def place_tile(self, row: int, col: int, tile_type: TileType) -> Tuple[bool, str]:
        if tile_type == TileType.EMPTY:
            return False, "不能放置空地"
        
        if not self.can_afford(tile_type):
            return False, "金币不足"
        
        can_place, reason = self.grid.can_place_tile(row, col, tile_type)
        if not can_place:
            return False, reason
        
        cost = self.get_tile_cost(tile_type)
        self.gold -= cost
        
        new_tile = Tile(tile_type)
        self.grid.set_tile_with_environment_update(row, col, new_tile)
        
        return True, f"放置了 {new_tile.name}"

    def get_environment_at(self, row: int, col: int) -> Optional[int]:
        return self.grid.get_environment(row, col)

    def get_environment_status_at(self, row: int, col: int) -> Tuple[str, float, int]:
        env = self.get_environment_at(row, col)
        if env is None:
            return '未知', 1.0, 0
        
        threshold = ENVIRONMENT_CONFIG['low_environment_threshold']
        if env >= threshold:
            return '良好', 1.0, env
        else:
            return '低下', ENVIRONMENT_CONFIG['low_environment_penalty'], env

    def _calculate_house_output(self, row: int, col: int, tile: Tile) -> float:
        if tile.type != TileType.HOUSE:
            return 0
        
        bonus_multiplier = 1.0 + self.grid.calculate_total_production_bonus()
        
        has_park_neighbor = self.grid.has_park_neighbor(row, col)
        
        output = tile.get_gold_per_second(
            bonus_multiplier=bonus_multiplier,
            has_park_neighbor=has_park_neighbor
        )
        
        _, penalty, _ = self.get_environment_status_at(row, col)
        output *= penalty
        
        return output

    def tick(self):
        self.tick_count += 1
        
        total_gold_earned = 0.0
        
        for row, col, tile in self.grid.get_all_tiles():
            if tile.type == TileType.HOUSE:
                output = self._calculate_house_output(row, col, tile)
                total_gold_earned += output
        
        self.gold += int(total_gold_earned)
        
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer <= 0:
                self.message = None

    def show_message(self, text: str, duration: int = 60):
        self.message = text
        self.message_timer = duration

    def get_selected_tile_name(self) -> str:
        if self.selected_tile_type:
            return TILE_CONFIG.get(self.selected_tile_type.value, {}).get('name', '未知')
        return '无'

    def calculate_average_environment(self) -> float:
        total = 0
        count = 0
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                env = self.get_environment_at(row, col)
                if env is not None:
                    total += env
                    count += 1
        return total / count if count > 0 else ENVIRONMENT_CONFIG['initial_environment']

    def calculate_next_tick_income(self) -> int:
        total = 0.0
        for row, col, tile in self.grid.get_all_tiles():
            if tile.type == TileType.HOUSE:
                output = self._calculate_house_output(row, col, tile)
                total += output
        return int(total)
