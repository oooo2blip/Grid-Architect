import pygame
from typing import Optional, Tuple, List, Dict, Any
from game import Game
from tiles import TileType
from config import (
    GRID_SIZE, CELL_SIZE, SIDEBAR_WIDTH, 
    SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, TILE_CONFIG, TECH_CONFIG
)


class UI:
    def __init__(self, game: Game):
        self.game = game
        self.screen: Optional[pygame.Surface] = None
        self.font_small: Optional[pygame.font.Font] = None
        self.font_medium: Optional[pygame.font.Font] = None
        self.font_large: Optional[pygame.font.Font] = None
        self.hovered_cell: Optional[Tuple[int, int]] = None
        self.hovered_button: Optional[TileType] = None
        self._button_rects = {}
        self._tech_button_rects: Dict[str, pygame.Rect] = {}
        self._upgrade_button_rect: Optional[pygame.Rect] = None
        self._tech_toggle_rect: Optional[pygame.Rect] = None

    def _load_chinese_font(self, size: int) -> pygame.font.Font:
        chinese_fonts = [
            'microsoftyahei',
            'simhei',
            'simsun',
            'msyh',
            'meiryo',
        ]
        
        for font_name in chinese_fonts:
            try:
                font = pygame.font.SysFont(font_name, size)
                test_surface = font.render("测试", True, (255, 255, 255))
                return font
            except:
                continue
        
        try:
            font = pygame.font.Font(None, size)
            return font
        except:
            return pygame.font.SysFont('arial', size)

    def initialize(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Grid Architect - 网格建筑师")
        
        self.font_small = self._load_chinese_font(18)
        self.font_medium = self._load_chinese_font(24)
        self.font_large = self._load_chinese_font(32)
        
        self._init_button_rects()

    def _init_button_rects(self):
        button_height = 70
        button_margin = 10
        start_y = 180
        
        tile_types = [TileType.HOUSE, TileType.FACTORY, TileType.PARK]
        for i, tile_type in enumerate(tile_types):
            x = GRID_SIZE * CELL_SIZE + button_margin
            y = start_y + i * (button_height + button_margin)
            width = SIDEBAR_WIDTH - 2 * button_margin
            height = button_height
            self._button_rects[tile_type] = pygame.Rect(x, y, width, height)

    def screen_to_grid(self, screen_x: int, screen_y: int) -> Optional[Tuple[int, int]]:
        if screen_x >= GRID_SIZE * CELL_SIZE:
            return None
        col = screen_x // CELL_SIZE
        row = screen_y // CELL_SIZE
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return (row, col)
        return None

    def get_clicked_tile_type(self, screen_x: int, screen_y: int) -> Optional[TileType]:
        for tile_type, rect in self._button_rects.items():
            if rect.collidepoint(screen_x, screen_y):
                return tile_type
        return None
    
    def get_clicked_tech(self, screen_x: int, screen_y: int) -> Optional[str]:
        if not self.game.show_tech_panel:
            return None
        for tech_key, rect in self._tech_button_rects.items():
            if rect.collidepoint(screen_x, screen_y):
                return tech_key
        return None
    
    def get_clicked_upgrade_button(self, screen_x: int, screen_y: int) -> bool:
        if self._upgrade_button_rect and self._upgrade_button_rect.collidepoint(screen_x, screen_y):
            return True
        return False
    
    def get_clicked_tech_toggle(self, screen_x: int, screen_y: int) -> bool:
        if self._tech_toggle_rect and self._tech_toggle_rect.collidepoint(screen_x, screen_y):
            return True
        return False

    def update_hover(self, screen_x: int, screen_y: int):
        self.hovered_cell = self.screen_to_grid(screen_x, screen_y)
        
        self.hovered_button = None
        for tile_type, rect in self._button_rects.items():
            if rect.collidepoint(screen_x, screen_y):
                self.hovered_button = tile_type
                break

    def draw_grid(self):
        grid_width = GRID_SIZE * CELL_SIZE
        
        pygame.draw.rect(self.screen, COLORS['background'], (0, 0, grid_width, SCREEN_HEIGHT))
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                tile = self.game.grid.get_tile(row, col)
                x = col * CELL_SIZE
                y = row * CELL_SIZE
                
                is_hovered = self.hovered_cell == (row, col)
                is_selected = self.game.selected_tile_position == (row, col)
                in_chain = self.game.grid.is_in_chain(row, col)
                
                if is_selected:
                    color = (100, 200, 255)
                elif is_hovered and self.game.selected_tile_type:
                    can_place, _ = self.game.grid.can_place_tile(row, col, self.game.selected_tile_type)
                    can_afford = self.game.can_afford(self.game.selected_tile_type)
                    if can_place and can_afford:
                        color = COLORS['cell_highlight']
                    else:
                        color = (200, 80, 80)
                elif is_hovered:
                    color = COLORS['cell_highlight']
                else:
                    color = tile.color if tile else COLORS['cell_empty']
                
                pygame.draw.rect(self.screen, color, (x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2))
                
                if in_chain:
                    pygame.draw.rect(self.screen, COLORS['chain_highlight'], 
                                   (x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4), 3)
                
                pygame.draw.rect(self.screen, COLORS['grid_line'], (x, y, CELL_SIZE, CELL_SIZE), 1)
                
                if not tile.is_empty:
                    self._draw_tile_icon(x, y, tile.type)
                    self._draw_tile_level(x, y, tile.level)

    def _draw_tile_icon(self, x: int, y: int, tile_type: TileType):
        center_x = x + CELL_SIZE // 2
        center_y = y + CELL_SIZE // 2
        
        icon_size = CELL_SIZE // 3
        
        if tile_type == TileType.HOUSE:
            points = [
                (center_x, center_y - icon_size),
                (center_x - icon_size, center_y),
                (center_x + icon_size, center_y),
            ]
            pygame.draw.polygon(self.screen, (139, 69, 19), points)
            pygame.draw.rect(self.screen, (139, 69, 19), 
                           (center_x - icon_size // 2, center_y, icon_size, icon_size // 2))
        
        elif tile_type == TileType.FACTORY:
            pygame.draw.rect(self.screen, (64, 64, 64),
                           (center_x - icon_size, center_y - icon_size // 2, 
                            icon_size * 2, icon_size))
            pygame.draw.rect(self.screen, (80, 80, 80),
                           (center_x - icon_size // 2, center_y - icon_size, 
                            icon_size // 2, icon_size // 2))
            pygame.draw.rect(self.screen, (80, 80, 80),
                           (center_x + icon_size // 4, center_y - icon_size, 
                            icon_size // 2, icon_size // 2))
        
        elif tile_type == TileType.PARK:
            pygame.draw.circle(self.screen, (34, 139, 34),
                             (center_x, center_y - icon_size // 3), icon_size)
            pygame.draw.rect(self.screen, (101, 67, 33),
                           (center_x - icon_size // 6, center_y, 
                            icon_size // 3, icon_size // 2))
    
    def _draw_tile_level(self, x: int, y: int, level: int):
        if level > 1:
            level_text = self.font_small.render(f"Lv.{level}", True, (255, 255, 255))
            text_rect = level_text.get_rect()
            text_rect.bottomright = (x + CELL_SIZE - 3, y + CELL_SIZE - 3)
            pygame.draw.rect(self.screen, (50, 50, 70), 
                           (text_rect.x - 2, text_rect.y - 2, 
                            text_rect.width + 4, text_rect.height + 4))
            self.screen.blit(level_text, text_rect)

    def draw_sidebar(self):
        sidebar_x = GRID_SIZE * CELL_SIZE
        
        pygame.draw.rect(self.screen, COLORS['sidebar_bg'], 
                        (sidebar_x, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT))
        
        pygame.draw.line(self.screen, COLORS['grid_line'], 
                        (sidebar_x, 0), (sidebar_x, SCREEN_HEIGHT), 2)
        
        self._draw_gold_display(sidebar_x)
        
        self._draw_environment_display(sidebar_x)
        
        self._draw_income_preview(sidebar_x)
        
        self._draw_tech_toggle_button(sidebar_x)
        
        self._draw_tile_buttons()
        
        self._draw_selected_tile_info(sidebar_x)
        
        self._draw_instructions(sidebar_x)
        
        self._draw_message()
        
        if self.game.show_tech_panel:
            self._draw_tech_panel()

    def _draw_tech_toggle_button(self, sidebar_x: int):
        padding = 15
        y = 135
        width = SIDEBAR_WIDTH - 2 * padding
        height = 30
        
        self._tech_toggle_rect = pygame.Rect(sidebar_x + padding, y, width, height)
        
        if self.game.show_tech_panel:
            bg_color = COLORS['button_selected']
            text = "关闭科技树"
        else:
            bg_color = COLORS['button_normal']
            text = "打开科技树"
        
        pygame.draw.rect(self.screen, bg_color, self._tech_toggle_rect)
        pygame.draw.rect(self.screen, COLORS['grid_line'], self._tech_toggle_rect, 2)
        
        text_surface = self.font_small.render(text, True, COLORS['text'])
        text_rect = text_surface.get_rect(center=self._tech_toggle_rect.center)
        self.screen.blit(text_surface, text_rect)

    def _draw_tech_panel(self):
        panel_width = 250
        panel_x = GRID_SIZE * CELL_SIZE - panel_width
        panel_y = 50
        panel_height = SCREEN_HEIGHT - 100
        
        pygame.draw.rect(self.screen, COLORS['tech_panel_bg'], 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(self.screen, COLORS['grid_line'], 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        title = self.font_medium.render("科技树", True, COLORS['text'])
        self.screen.blit(title, (panel_x + 10, panel_y + 10))
        
        techs = self.game.tech_manager.get_available_techs(self.game.gold)
        self._tech_button_rects = {}
        
        y_offset = 50
        tech_height = 60
        margin = 10
        
        for tech in techs:
            tech_rect = pygame.Rect(
                panel_x + margin, 
                panel_y + y_offset, 
                panel_width - 2 * margin, 
                tech_height
            )
            self._tech_button_rects[tech['key']] = tech_rect
            
            if tech['unlocked']:
                bg_color = COLORS['tech_unlocked']
                text_color = (255, 255, 255)
            elif tech['can_unlock']:
                bg_color = COLORS['tech_available']
                text_color = (255, 255, 255)
            else:
                bg_color = COLORS['tech_locked']
                text_color = (200, 200, 200)
            
            pygame.draw.rect(self.screen, bg_color, tech_rect)
            pygame.draw.rect(self.screen, COLORS['grid_line'], tech_rect, 2)
            
            name_text = self.font_small.render(tech['name'], True, text_color)
            cost_text = self.font_small.render(f"费用: {tech['cost']}", True, 
                                              (255, 215, 0) if tech['can_unlock'] and not tech['unlocked'] else text_color)
            desc_text = self.font_small.render(tech['description'], True, text_color)
            
            self.screen.blit(name_text, (tech_rect.x + 5, tech_rect.y + 5))
            self.screen.blit(cost_text, (tech_rect.x + 5, tech_rect.y + 22))
            self.screen.blit(desc_text, (tech_rect.x + 5, tech_rect.y + 40))
            
            if tech['unlocked']:
                unlocked_text = self.font_small.render("✓ 已解锁", True, (255, 255, 255))
                self.screen.blit(unlocked_text, (tech_rect.right - 70, tech_rect.y + 5))
            
            y_offset += tech_height + margin

    def _draw_gold_display(self, sidebar_x: int):
        padding = 15
        y = padding
        
        title_text = self.font_large.render("金币", True, COLORS['text'])
        gold_text = self.font_large.render(f"{self.game.gold}", True, (255, 215, 0))
        
        self.screen.blit(title_text, (sidebar_x + padding, y))
        self.screen.blit(gold_text, (sidebar_x + padding + 80, y))

    def _get_environment_color(self, env_value: int) -> Tuple[int, int, int]:
        if env_value >= 70:
            return (76, 175, 80)
        elif env_value >= 40:
            return (255, 193, 7)
        else:
            return (244, 67, 54)

    def _draw_environment_display(self, sidebar_x: int):
        padding = 15
        y = 55
        
        title_text = self.font_medium.render("环境", True, COLORS['text'])
        self.screen.blit(title_text, (sidebar_x + padding, y))
        
        avg_env = int(self.game.calculate_average_environment())
        env_color = self._get_environment_color(avg_env)
        
        avg_text = self.font_medium.render(f"{avg_env}", True, env_color)
        self.screen.blit(avg_text, (sidebar_x + padding + 80, y))
        
        bar_width = SIDEBAR_WIDTH - 2 * padding - 80
        bar_height = 8
        bar_x = sidebar_x + padding
        bar_y = y + 30
        
        pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        
        fill_width = int(bar_width * (avg_env / 100))
        pygame.draw.rect(self.screen, env_color, (bar_x, bar_y, fill_width, bar_height))
        
        if self.hovered_cell:
            row, col = self.hovered_cell
            status, multiplier, env_value = self.game.get_environment_status_at(row, col)
            pos_text = self.font_small.render(f"位置: ({row},{col})", True, COLORS['text_dark'])
            self.screen.blit(pos_text, (sidebar_x + padding, bar_y + 15))

    def _draw_income_preview(self, sidebar_x: int):
        padding = 15
        y = 105
        
        next_income = self.game.calculate_next_tick_income()
        
        if next_income >= 0:
            preview_text = self.font_small.render(f"净收入: +{next_income}", True, (76, 175, 80))
        else:
            preview_text = self.font_small.render(f"净收入: {next_income}", True, (244, 67, 54))
        
        tick_text = self.font_small.render(f"时间: {self.game.tick_count}s", True, COLORS['text_dark'])
        
        self.screen.blit(preview_text, (sidebar_x + padding, y))
        self.screen.blit(tick_text, (sidebar_x + padding, y + 18))

    def _draw_tile_buttons(self):
        for tile_type, rect in self._button_rects.items():
            config = TILE_CONFIG[tile_type.value]
            is_selected = self.game.selected_tile_type == tile_type
            is_hovered = self.hovered_button == tile_type
            can_afford = self.game.can_afford(tile_type)
            
            if is_selected:
                bg_color = COLORS['button_selected']
            elif is_hovered:
                bg_color = COLORS['button_hover']
            else:
                bg_color = COLORS['button_normal']
            
            if not can_afford:
                bg_color = (50, 50, 50)
            
            pygame.draw.rect(self.screen, bg_color, rect)
            pygame.draw.rect(self.screen, COLORS['grid_line'], rect, 2)
            
            padding = 8
            name_text = self.font_medium.render(config['name'], True, COLORS['text'])
            cost_text = self.font_small.render(f"费用: {config['cost']}", True, (255, 215, 0) if can_afford else (128, 128, 128))
            desc_text = self.font_small.render(config['description'], True, COLORS['text_dark'])
            
            self.screen.blit(name_text, (rect.x + padding, rect.y + padding))
            self.screen.blit(cost_text, (rect.x + padding, rect.y + padding + 25))
            self.screen.blit(desc_text, (rect.x + padding, rect.y + padding + 42))

    def _draw_selected_tile_info(self, sidebar_x: int):
        selected_info = self.game.get_selected_tile_info()
        if not selected_info:
            return
        
        padding = 15
        y = 420
        
        tile = selected_info['tile']
        level = selected_info['level']
        can_upgrade = selected_info['can_upgrade']
        upgrade_cost = selected_info['upgrade_cost']
        in_chain = selected_info['in_chain']
        chain_length = selected_info['chain_length']
        
        pygame.draw.rect(self.screen, (40, 44, 52), 
                        (sidebar_x + padding - 5, y - 5, SIDEBAR_WIDTH - 2 * padding + 10, 120))
        
        title_text = self.font_medium.render(f"已选中: {tile.name}", True, COLORS['text'])
        level_text = self.font_small.render(f"等级: Lv.{level}", True, (255, 215, 0))
        self.screen.blit(title_text, (sidebar_x + padding, y))
        self.screen.blit(level_text, (sidebar_x + padding, y + 25))
        
        if in_chain:
            chain_text = self.font_small.render(f"连锁: {chain_length} 个 (+{(chain_length-1)*10}%加成)", True, COLORS['chain_highlight'])
            self.screen.blit(chain_text, (sidebar_x + padding, y + 45))
        
        if can_upgrade:
            button_width = SIDEBAR_WIDTH - 2 * padding
            button_height = 35
            button_x = sidebar_x + padding
            button_y = y + 65
            
            self._upgrade_button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            
            can_afford_upgrade = self.game.gold >= upgrade_cost
            
            if can_afford_upgrade:
                bg_color = (76, 175, 80)
            else:
                bg_color = (100, 100, 100)
            
            pygame.draw.rect(self.screen, bg_color, self._upgrade_button_rect)
            pygame.draw.rect(self.screen, COLORS['grid_line'], self._upgrade_button_rect, 2)
            
            upgrade_text = self.font_small.render(f"升级 (费用: {upgrade_cost})", True, COLORS['text'])
            text_rect = upgrade_text.get_rect(center=self._upgrade_button_rect.center)
            self.screen.blit(upgrade_text, text_rect)
        else:
            self._upgrade_button_rect = None
            max_text = self.font_small.render("已达最高等级", True, COLORS['text_dark'])
            self.screen.blit(max_text, (sidebar_x + padding, y + 65))

    def _draw_instructions(self, sidebar_x: int):
        padding = 15
        y = SCREEN_HEIGHT - 90
        
        instructions = [
            "操作说明:",
            "左键: 放置建筑/选中已有建筑",
            "右键: 选中建筑查看详情",
            "点击建筑可升级",
        ]
        
        for i, text in enumerate(instructions):
            rendered = self.font_small.render(text, True, COLORS['text_dark'])
            self.screen.blit(rendered, (sidebar_x + padding, y + i * 18))

    def _draw_message(self):
        if self.game.message:
            padding = 20
            y = SCREEN_HEIGHT - 50
            
            msg_surface = self.font_medium.render(self.game.message, True, COLORS['text'])
            msg_width = msg_surface.get_width() + padding * 2
            msg_height = msg_surface.get_height() + padding
            
            bg_rect = pygame.Rect(
                (GRID_SIZE * CELL_SIZE - msg_width) // 2,
                y,
                msg_width,
                msg_height
            )
            
            pygame.draw.rect(self.screen, (50, 50, 70), bg_rect)
            pygame.draw.rect(self.screen, COLORS['text'], bg_rect, 2)
            
            self.screen.blit(msg_surface, (bg_rect.x + padding, bg_rect.y + padding // 2))
    
    def _draw_event_banner(self):
        event_info = self.game.get_current_event_info()
        if not event_info:
            return
        
        banner_height = 40
        banner_rect = pygame.Rect(0, 0, GRID_SIZE * CELL_SIZE, banner_height)
        
        pygame.draw.rect(self.screen, COLORS['event_banner'], banner_rect)
        pygame.draw.rect(self.screen, event_info['color'], banner_rect, 3)
        
        event_text = self.font_medium.render(
            f"事件: {event_info['name']} - 剩余 {event_info['remaining_time']}秒", 
            True, event_info['color']
        )
        text_rect = event_text.get_rect(center=banner_rect.center)
        self.screen.blit(event_text, text_rect)

    def render(self):
        self.screen.fill(COLORS['background'])
        self.draw_grid()
        self.draw_sidebar()
        self._draw_event_banner()
        pygame.display.flip()

    def quit(self):
        pygame.quit()
