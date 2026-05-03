import pygame
from typing import Optional, Tuple
from game import Game
from tiles import TileType
from config import (
    GRID_SIZE, CELL_SIZE, SIDEBAR_WIDTH, 
    SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, TILE_CONFIG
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
        
        self.font_small = self._load_chinese_font(20)
        self.font_medium = self._load_chinese_font(28)
        self.font_large = self._load_chinese_font(36)
        
        self._init_button_rects()

    def _init_button_rects(self):
        button_height = 80
        button_margin = 10
        start_y = 220
        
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
                is_selected = self.game.selected_tile_type is not None
                
                if is_hovered and is_selected:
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
                
                pygame.draw.rect(self.screen, COLORS['grid_line'], (x, y, CELL_SIZE, CELL_SIZE), 1)
                
                if not tile.is_empty:
                    self._draw_tile_icon(x, y, tile.type)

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

    def draw_sidebar(self):
        sidebar_x = GRID_SIZE * CELL_SIZE
        
        pygame.draw.rect(self.screen, COLORS['sidebar_bg'], 
                        (sidebar_x, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT))
        
        pygame.draw.line(self.screen, COLORS['grid_line'], 
                        (sidebar_x, 0), (sidebar_x, SCREEN_HEIGHT), 2)
        
        self._draw_gold_display(sidebar_x)
        
        self._draw_environment_display(sidebar_x)
        
        self._draw_income_preview(sidebar_x)
        
        self._draw_tile_buttons()
        
        self._draw_instructions(sidebar_x)
        
        self._draw_message()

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
        y = 70
        
        title_text = self.font_medium.render("环境", True, COLORS['text'])
        self.screen.blit(title_text, (sidebar_x + padding, y))
        
        if self.hovered_cell:
            row, col = self.hovered_cell
            status, multiplier, env_value = self.game.get_environment_status_at(row, col)
            env_color = self._get_environment_color(env_value)
            
            pos_text = self.font_small.render(f"位置: ({row},{col})", True, COLORS['text_dark'])
            env_text = self.font_medium.render(f"{env_value}", True, env_color)
            status_text = self.font_small.render(f"状态: {status}", True, env_color)
            
            if multiplier < 1.0:
                penalty_text = self.font_small.render(f"产出: {int(multiplier * 100)}%", True, (244, 67, 54))
            else:
                penalty_text = self.font_small.render(f"产出: 100%", True, (76, 175, 80))
            
            self.screen.blit(pos_text, (sidebar_x + padding, y + 30))
            self.screen.blit(env_text, (sidebar_x + padding + 80, y))
            self.screen.blit(status_text, (sidebar_x + padding, y + 50))
            self.screen.blit(penalty_text, (sidebar_x + padding, y + 70))
        else:
            avg_env = int(self.game.calculate_average_environment())
            env_color = self._get_environment_color(avg_env)
            
            avg_text = self.font_medium.render(f"{avg_env}", True, env_color)
            hint_text = self.font_small.render("(平均环境)", True, COLORS['text_dark'])
            hint2_text = self.font_small.render("悬停格子查看详情", True, COLORS['text_dark'])
            
            self.screen.blit(avg_text, (sidebar_x + padding + 80, y))
            self.screen.blit(hint_text, (sidebar_x + padding, y + 30))
            self.screen.blit(hint2_text, (sidebar_x + padding, y + 50))

    def _draw_income_preview(self, sidebar_x: int):
        padding = 15
        y = 160
        
        next_income = self.game.calculate_next_tick_income()
        
        preview_text = self.font_small.render(f"下秒收入: +{next_income}", True, (76, 175, 80))
        tick_text = self.font_small.render(f"时间: {self.game.tick_count}s", True, COLORS['text_dark'])
        
        self.screen.blit(preview_text, (sidebar_x + padding, y))
        self.screen.blit(tick_text, (sidebar_x + padding, y + 20))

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
            
            padding = 10
            name_text = self.font_medium.render(config['name'], True, COLORS['text'])
            cost_text = self.font_small.render(f"费用: {config['cost']}", True, (255, 215, 0) if can_afford else (128, 128, 128))
            desc_text = self.font_small.render(config['description'], True, COLORS['text_dark'])
            
            self.screen.blit(name_text, (rect.x + padding, rect.y + padding))
            self.screen.blit(cost_text, (rect.x + padding, rect.y + padding + 25))
            self.screen.blit(desc_text, (rect.x + padding, rect.y + padding + 45))

    def _draw_instructions(self, sidebar_x: int):
        padding = 15
        y = SCREEN_HEIGHT - 100
        
        instructions = [
            "操作说明:",
            "点击左侧选择建筑",
            "点击网格放置建筑",
            "工厂和公园不能相邻",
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

    def render(self):
        self.screen.fill(COLORS['background'])
        self.draw_grid()
        self.draw_sidebar()
        pygame.display.flip()

    def quit(self):
        pygame.quit()
