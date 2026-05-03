import pygame
from typing import Tuple, Optional, Dict, Any
from grid import Grid
from tiles import Tile, TileType
from events import EventManager
from tech import TechManager
from config import (
    GRID_SIZE, INITIAL_GOLD, TILE_CONFIG, 
    ENVIRONMENT_CONFIG, CHAIN_CONFIG
)


class Game:
    def __init__(self):
        self.grid = Grid(GRID_SIZE)
        self.gold = INITIAL_GOLD
        self.tick_count = 0
        self.selected_tile_type: Optional[TileType] = TileType.HOUSE
        self.selected_tile_position: Optional[Tuple[int, int]] = None
        self.message: Optional[str] = None
        self.message_timer = 0
        self.event_manager = EventManager()
        self.tech_manager = TechManager()
        self.show_tech_panel: bool = False
    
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
        tech_park_range_bonus = self.tech_manager.get_park_range_bonus()
        self.grid.set_tile_with_environment_update(row, col, new_tile, tech_park_range_bonus)
        self.grid.update_chain_groups()
        
        return True, f"放置了 {new_tile.name}"
    
    def upgrade_tile(self, row: int, col: int) -> Tuple[bool, str]:
        tile = self.grid.get_tile(row, col)
        if not tile or tile.is_empty:
            return False, "该位置没有建筑"
        
        if not tile.can_upgrade():
            return False, "该建筑已达最高等级"
        
        upgrade_cost = tile.get_upgrade_cost()
        if self.gold < upgrade_cost:
            return False, f"金币不足，升级需要 {upgrade_cost} 金币"
        
        old_level = tile.level
        self.gold -= upgrade_cost
        tile.upgrade()
        new_level = tile.level
        
        tech_park_range_bonus = self.tech_manager.get_park_range_bonus()
        self.grid.reapply_tile_environment_effects(row, col, old_level, new_level, tech_park_range_bonus)
        
        self.grid.update_chain_groups()
        
        return True, f"{tile.name} 升级到 Lv.{tile.level}！"
    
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
    
    def _calculate_maintenance_cost(self) -> int:
        total_cost = 0
        for row, col, tile in self.grid.get_all_tiles():
            total_cost += tile.get_maintenance_cost()
        return total_cost
    
    def _calculate_house_output(self, row: int, col: int, tile: Tile) -> float:
        if tile.type != TileType.HOUSE:
            return 0
        
        tech_pollution_reduction = self.tech_manager.get_total_pollution_reduction()
        bonus_multiplier = 1.0 + self.grid.calculate_total_production_bonus(tech_pollution_reduction)
        
        has_park_neighbor = self.grid.has_park_neighbor(row, col)
        
        chain_bonus = 1.0 + self.grid.get_house_chain_bonus_at(row, col)
        
        event_multiplier = self.event_manager.get_event_multiplier('house_gold')
        
        tech_bonus = 1.0 + self.tech_manager.get_total_revenue_bonus()
        
        output = tile.get_gold_per_second(
            bonus_multiplier=bonus_multiplier,
            has_park_neighbor=has_park_neighbor,
            chain_bonus=chain_bonus,
            event_multiplier=event_multiplier,
            tech_bonus=tech_bonus
        )
        
        _, penalty, _ = self.get_environment_status_at(row, col)
        output *= penalty
        
        return output
    
    def _apply_event_effects(self):
        env_damage = self.event_manager.get_event_environment_damage()
        if env_damage != 0:
            for row in range(GRID_SIZE):
                for col in range(GRID_SIZE):
                    current = self.grid.get_environment(row, col)
                    if current is not None:
                        self.grid._modify_environment(row, col, env_damage)
    
    def tick(self):
        self.tick_count += 1
        
        event_result = self.event_manager.tick()
        if event_result:
            self.show_message(f"事件: {event_result['name']} - {event_result['description']}", duration=120)
        
        self._apply_event_effects()
        
        total_gold_earned = 0.0
        
        for row, col, tile in self.grid.get_all_tiles():
            if tile.type == TileType.HOUSE:
                output = self._calculate_house_output(row, col, tile)
                total_gold_earned += output
        
        maintenance_cost = self._calculate_maintenance_cost()
        net_gold = int(total_gold_earned) - maintenance_cost
        
        self.gold = max(0, self.gold + net_gold)
        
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
        
        maintenance_cost = self._calculate_maintenance_cost()
        return int(total) - maintenance_cost
    
    def get_current_event_info(self) -> Optional[Dict[str, Any]]:
        return self.event_manager.get_current_event_info()
    
    def unlock_tech(self, tech_key: str) -> Tuple[bool, str]:
        success, message, new_gold = self.tech_manager.unlock_tech(tech_key, self.gold)
        if success:
            self.gold = new_gold
        return success, message
    
    def select_tile_position(self, row: int, col: int):
        tile = self.grid.get_tile(row, col)
        if tile and not tile.is_empty:
            self.selected_tile_position = (row, col)
        else:
            self.selected_tile_position = None
    
    def get_selected_tile_info(self) -> Optional[Dict[str, Any]]:
        if not self.selected_tile_position:
            return None
        
        row, col = self.selected_tile_position
        tile = self.grid.get_tile(row, col)
        if not tile or tile.is_empty:
            return None
        
        chain_length = self.grid.get_chain_length_at(row, col, tile.type)
        in_chain = self.grid.is_in_chain(row, col)
        has_park_adjacent = self.grid.has_house_park_adjacency(row, col)
        
        return {
            'position': (row, col),
            'tile': tile,
            'type': tile.type,
            'level': tile.level,
            'can_upgrade': tile.can_upgrade(),
            'upgrade_cost': tile.get_upgrade_cost() if tile.can_upgrade() else 0,
            'chain_length': chain_length,
            'in_chain': in_chain,
            'has_park_adjacent': has_park_adjacent,
        }
