import pygame
import pytmx
from scripts.hazards import Saw

NEIGHBOR_OFFSETS = [(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (0, 0), (-1, 1), (0, 1), (1, 1)]
PHYSICS_TILES = {'grass', 'stone', 'tileset', 'terrain'}

class Tilemap:
    def __init__(self, game, tile_size=16):
        self.game = game
        self.tile_size = tile_size
        self.tilemap = {}
        self.offgrid_tiles = []
        self.tmx_data = None
        self.saws = []
        self.death_zones = []
        self.spawn_p1 = None
        self.spawn_p2 = None
        self.goal_rect = None

    def load_tmx(self, path):
        self.tmx_data = pytmx.load_pygame(path)
        self.tile_size = self.tmx_data.tilewidth
        self.tilemap = {}
        self.offgrid_tiles = []
        self.saws = []
        self.death_zones = []
        self.spawn_p1 = None
        self.spawn_p2 = None
        self.goal_rect = None

        for layer in self.tmx_data.layers:
            layer_name = (layer.name or '').strip().lower()

            if isinstance(layer, pytmx.TiledTileLayer):
                if not layer.visible:
                    continue
                is_solid = layer.properties.get('solid', True)
                for x, y, gid in layer:
                    if gid != 0:
                        tile_img = self.tmx_data.get_tile_image_by_gid(gid)
                        if tile_img:
                            loc_key = f"{x};{y}"
                            tile_info = {
                                'type': 'tileset' if is_solid else 'decor',
                                'img': tile_img,
                                'pos': (x, y)
                            }
                            if is_solid:
                                self.tilemap[loc_key] = tile_info
                            else:
                                self.offgrid_tiles.append({
                                    'type': 'decor',
                                    'img': tile_img,
                                    'pos': (x * self.tile_size, y * self.tile_size)
                                })

            elif isinstance(layer, pytmx.TiledObjectGroup):
                is_death_layer = layer_name in ('death', 'death_zone', 'death_zones', 'hazard', 'hazards', 'spikes')

                for obj in layer:
                    obj_name = (obj.name or '').strip().lower()
                    obj_type = (obj.type or '').strip().lower()
                    tags = {obj_name, obj_type}
                    props = getattr(obj, 'properties', {}) or {}

                    if 'saw' in tags or layer_name in ('saw', 'saws'):
                        move_range = float(props.get('move_range', 0))
                        speed = float(props.get('speed', 1.0))
                        axis = str(props.get('axis', 'x')).strip().lower()
                        cx = obj.x + (obj.width / 2 if obj.width else 0)
                        cy = obj.y + (obj.height / 2 if obj.height else 0)
                        self.saws.append(
                            Saw(self.game, (cx, cy), move_range=move_range, speed=speed, axis=axis)
                        )
                    elif is_death_layer or tags & {'death', 'death_zone', 'spike', 'spikes', 'hazard'}:
                        self.death_zones.append(
                            pygame.Rect(obj.x, obj.y, obj.width or self.tile_size, obj.height or self.tile_size)
                        )
                    elif tags & {'p1', 'player1', 'player_1', 'spawn1', 'spawn_p1', 'p1_spawn', 'spawn'}:
                        if self.spawn_p1 is None:
                            self.spawn_p1 = (obj.x, obj.y)
                        elif self.spawn_p2 is None:
                            self.spawn_p2 = (obj.x, obj.y)
                    elif tags & {'p2', 'player2', 'player_2', 'spawn2', 'spawn_p2', 'p2_spawn'}:
                        self.spawn_p2 = (obj.x, obj.y)
                    elif tags & {'goal', 'finish', 'end', 'ship', 'ufo'}:
                        self.goal_rect = pygame.Rect(obj.x, obj.y, obj.width or 24, obj.height or 24)

    def tiles_around(self, pos):
        tiles = []
        tile_loc = (int(pos[0] // self.tile_size), int(pos[1] // self.tile_size))
        for offset in NEIGHBOR_OFFSETS:
            check_loc = f"{tile_loc[0] + offset[0]};{tile_loc[1] + offset[1]}"
            if check_loc in self.tilemap:
                tiles.append(self.tilemap[check_loc])
        return tiles

    def physics_rects_around(self, pos):
        rects = []
        for tile in self.tiles_around(pos):
            if tile['type'] in PHYSICS_TILES:
                rects.append(pygame.Rect(
                    tile['pos'][0] * self.tile_size,
                    tile['pos'][1] * self.tile_size,
                    self.tile_size,
                    self.tile_size
                ))
        return rects

    def render(self, surf, offset=(0, 0)):
        for tile in self.offgrid_tiles:
            surf.blit(tile['img'], (tile['pos'][0] - offset[0], tile['pos'][1] - offset[1]))

        start_x = offset[0] // self.tile_size
        end_x = (offset[0] + surf.get_width()) // self.tile_size + 1
        start_y = offset[1] // self.tile_size
        end_y = (offset[1] + surf.get_height()) // self.tile_size + 1

        for x in range(start_x, end_x):
            for y in range(start_y, end_y):
                loc = f"{x};{y}"
                if loc in self.tilemap:
                    tile = self.tilemap[loc]
                    surf.blit(
                        tile['img'],
                        (tile['pos'][0] * self.tile_size - offset[0], tile['pos'][1] * self.tile_size - offset[1])
                    )
