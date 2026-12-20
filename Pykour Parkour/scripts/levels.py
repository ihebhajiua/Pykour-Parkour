import pygame
from scripts.hazards import Saw
#assigning level data 
LEVELS = {
    1: {
        'name': 'LEVEL 1',
        'map': 'data/maps/maptest1.tmx',
        'music': 'data/sfx/level1.wav',
        'bg': 'background_1',
        'clouds': 'clouds_1',
        'goal_img': 'goal_1',
        'scroll_speed': 0.55,
        'p1_spawn': (40, 50),
        'p2_spawn': (55, 50),
        'goal': (450, 96, 16, 32),
        'saws': [
            {'pos': (150, 140), 'move_range': (0, 0), 'speed': 0.0},
            {'pos': (220, 100), 'move_range': (0, 40), 'speed': 0.8},
        ],
    },
    2: {
        'name': 'LEVEL 2',
        'map': 'data/maps/maptest2.tmx',
        'music': 'data/sfx/level2.wav',
        'bg': 'background_2',
        'clouds': 'clouds_2',
        'goal_img': 'goal_2',
        'scroll_speed': 0.70,
        'p1_spawn': (40, 50),
        'p2_spawn': (55, 50),
        'goal': (450, 96, 16, 32),
        'saws': [
            {'pos': (150, 140), 'move_range': (0, 0), 'speed': 0.0},
            {'pos': (220, 100), 'move_range': (0, 40), 'speed': 0.8},
        ],
    },
    3: {
        'name': 'LEVEL 3',
        'map': 'data/maps/maptest3.tmx',
        'music': 'data/sfx/level3.wav',
        'bg': 'background_3',
        'clouds': 'clouds_3',
        'goal_img': 'goal_3',
        'scroll_speed': 0.85,
        'p1_spawn': (40, 50),
        'p2_spawn': (55, 50),
        'goal': (450, 96, 16, 32),
        'saws': [
            {'pos': (150, 140), 'move_range': (0, 0), 'speed': 0.0},
            {'pos': (220, 100), 'move_range': (0, 40), 'speed': 0.8},
        ],
    },
}


def build_level_objects(game, level_id):
    data = LEVELS[level_id]
    goal_rect = pygame.Rect(*data['goal'])
    saws = [
        Saw(game, cfg['pos'], move_range=cfg['move_range'], speed=cfg['speed'])
        for cfg in data['saws']
    ]
    return data, goal_rect, saws

