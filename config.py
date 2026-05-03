GRID_SIZE = 10
CELL_SIZE = 60
SIDEBAR_WIDTH = 200
SCREEN_WIDTH = GRID_SIZE * CELL_SIZE + SIDEBAR_WIDTH
SCREEN_HEIGHT = GRID_SIZE * CELL_SIZE

TICK_INTERVAL = 1000

INITIAL_GOLD = 100

COLORS = {
    'background': (40, 44, 52),
    'grid_line': (60, 64, 72),
    'cell_empty': (50, 54, 62),
    'cell_highlight': (100, 149, 237),
    'house': (255, 193, 7),
    'factory': (128, 128, 128),
    'park': (76, 175, 80),
    'sidebar_bg': (30, 34, 42),
    'text': (255, 255, 255),
    'text_dark': (150, 150, 150),
    'button_normal': (60, 64, 72),
    'button_hover': (80, 84, 92),
    'button_selected': (100, 149, 237),
}

TILE_CONFIG = {
    'house': {
        'name': '房屋',
        'cost': 50,
        'base_gold_per_second': 5,
        'description': '每秒产出金币',
        'color': COLORS['house'],
    },
    'factory': {
        'name': '工厂',
        'cost': 80,
        'production_bonus': 0.5,
        'environment_impact': -10,
        'description': '提升全局产出，降低环境',
        'color': COLORS['factory'],
    },
    'park': {
        'name': '公园',
        'cost': 30,
        'environment_boost': 15,
        'neighbor_house_bonus': 0.3,
        'description': '提升环境，增加周围房屋收益',
        'color': COLORS['park'],
    },
}

ENVIRONMENT_CONFIG = {
    'min_environment': 0,
    'max_environment': 100,
    'initial_environment': 80,
    'low_environment_threshold': 40,
    'low_environment_penalty': 0.5,
}
