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
    'chain_highlight': (255, 105, 180),
    'event_banner': (50, 50, 70),
    'tech_panel_bg': (25, 28, 35),
    'tech_unlocked': (76, 175, 80),
    'tech_locked': (100, 100, 100),
    'tech_available': (100, 149, 237),
}

TILE_CONFIG = {
    'house': {
        'name': '房屋',
        'cost': 50,
        'base_gold_per_second': 5,
        'description': '每秒产出金币',
        'color': COLORS['house'],
        'chain_bonus_per_additional': 0.10,
        'upgrade_cost': [0, 100, 200],
        'upgrade_multiplier': [1.0, 1.5, 2.0],
        'maintenance_cost': 1,
    },
    'factory': {
        'name': '工厂',
        'cost': 80,
        'production_bonus': 0.5,
        'environment_impact': -10,
        'description': '提升全局产出，降低环境',
        'color': COLORS['factory'],
        'chain_production_bonus': 0.2,
        'chain_environment_penalty': -5,
        'upgrade_cost': [0, 150, 300],
        'upgrade_production_multiplier': [1.0, 1.5, 2.0],
        'upgrade_environment_multiplier': [1.0, 1.3, 1.6],
        'maintenance_cost': 2,
    },
    'park': {
        'name': '公园',
        'cost': 30,
        'environment_boost': 15,
        'neighbor_house_bonus': 0.3,
        'description': '提升环境，增加周围房屋收益',
        'color': COLORS['park'],
        'house_park_env_bonus': 5,
        'upgrade_cost': [0, 60, 120],
        'upgrade_environment_multiplier': [1.0, 1.5, 2.0],
        'upgrade_range': [1, 2, 3],
        'maintenance_cost': 0,
    },
}

ENVIRONMENT_CONFIG = {
    'min_environment': 0,
    'max_environment': 100,
    'initial_environment': 80,
    'low_environment_threshold': 40,
    'low_environment_penalty': 0.5,
}

CHAIN_CONFIG = {
    'min_chain_length': 2,
    'house_chain_bonus_per': 0.10,
    'factory_chain_production_bonus': 0.2,
    'factory_chain_env_penalty': -5,
    'house_park_env_bonus': 5,
}

EVENT_CONFIG = {
    'min_interval_seconds': 30,
    'max_interval_seconds': 60,
    'default_duration': 10,
    'events': {
        'economic_boom': {
            'name': '经济繁荣',
            'description': '所有房屋收益 +50%',
            'house_gold_multiplier': 1.5,
            'duration': 10,
            'color': (255, 215, 0),
        },
        'pollution_outbreak': {
            'name': '污染爆发',
            'description': '环境值快速下降',
            'environment_damage_per_second': -5,
            'duration': 5,
            'color': (128, 128, 128),
        },
        'green_movement': {
            'name': '绿化运动',
            'description': '公园效果翻倍',
            'park_effect_multiplier': 2.0,
            'duration': 15,
            'color': (76, 175, 80),
        },
    }
}

TECH_CONFIG = {
    'techs': {
        'increased_revenue': {
            'name': '增收政策',
            'description': '+10% 总收益',
            'cost': 500,
            'revenue_bonus': 0.10,
            'unlocked': False,
            'requires': [],
        },
        'pollution_reduction': {
            'name': '减排技术',
            'description': '降低污染影响 30%',
            'cost': 600,
            'pollution_reduction': 0.30,
            'unlocked': False,
            'requires': ['increased_revenue'],
        },
        'park_expansion': {
            'name': '公园扩展',
            'description': '提升公园范围 +1',
            'cost': 400,
            'park_range_bonus': 1,
            'unlocked': False,
            'requires': [],
        },
        'advanced_tech': {
            'name': '高级科技',
            'description': '+20% 总收益，污染降低 20%',
            'cost': 1000,
            'revenue_bonus': 0.20,
            'pollution_reduction': 0.20,
            'unlocked': False,
            'requires': ['pollution_reduction', 'park_expansion'],
        },
    }
}
