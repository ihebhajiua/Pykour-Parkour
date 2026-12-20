import pygame
from scripts.entities import Player
from scripts.tilemap import Tilemap
from scripts.clouds import Clouds
from scripts.assets import load_game_assets
from scripts.audio import AudioManager
from scripts.levels import build_level_objects
from scripts.ui import UIManager
from scripts.controls import ControlsHandler
from scripts.fsm import GameFSM
from scripts.events import (
    START_LEVEL, PAUSE_GAME, RESUME_GAME, OPEN_SETTINGS, CLOSE_SETTINGS,
    RETURN_MENU, PLAYER_DIED, PLAYER_FINISHED, LEVEL_ENDED, post_event
)

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        pygame.display.set_caption("Pykour Parkour")
        # 3 resolution options: small windowed, default windowed, fullscreen 
        self.res_options = [
            {'name': 'SMALL (640x480)', 'size': (640, 480), 'fullscreen': False},
            {'name': 'DEFAULT (960x720)', 'size': (960, 720), 'fullscreen': False},
            {'name': 'FULLSCREEN', 'size': (0, 0), 'fullscreen': True},
        ]
        # default to the second option (index 1) for a 960x720 windowed mode
        self.res_index = 1
        # create a display surface 
        self.display = pygame.Surface((480, 360))
        self.apply_resolution()

        self.num_players = 2
        self.selected_level = 1
        self.clock = pygame.time.Clock()
        self.running = True
        self.players = []

        self.assets = load_game_assets()
        self.audio = AudioManager(initial_volume=0.5)
        self.ui = UIManager(self)
        self.controls = ControlsHandler(self)
        self.settings_return_state = 'menu'

        transitions = {
            ('menu', START_LEVEL): 'playing',
            ('menu', OPEN_SETTINGS): 'settings',
            ('settings', CLOSE_SETTINGS): 'menu',
            ('playing', PAUSE_GAME): 'paused',
            ('playing', LEVEL_ENDED): 'score',
            ('paused', RESUME_GAME): 'playing',
            ('paused', OPEN_SETTINGS): 'settings',
            ('paused', START_LEVEL): 'playing',
            ('paused', RETURN_MENU): 'menu',
            ('score', START_LEVEL): 'playing',
            ('score', RETURN_MENU): 'menu',
        }

        on_enter = {
            'menu': self.on_enter_menu,
            'playing': self.on_enter_playing,
            'paused': self.on_enter_paused,
            'settings': self.on_enter_settings,
            'score': self.on_enter_score,
        }

        self.fsm = GameFSM(initial_state='menu', transitions=transitions, on_enter=on_enter)
        self.on_enter_menu(None)
    # helper method to get mouse position relative to the display surface
    def get_mouse_pos(self):
        mx, my = pygame.mouse.get_pos()
        sw, sh = self.screen.get_size()
        dw, dh = self.display.get_size()
        return (int(mx * dw / sw), int(my * dh / sh))

    def apply_resolution(self):
        opt = self.res_options[self.res_index]
        if opt['fullscreen']:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(opt['size'])
    # event handlers for FSM state transitions

    # main menu elements, background, and music
    def on_enter_menu(self, event):
        self.current_bg = self.assets['background_menu']
        self.clouds = Clouds(self.assets['clouds_menu'], count=7, scale=1.0)
        self.audio.play_music('data/sfx/mainmenu.wav', force_restart=True)

    def on_enter_settings(self, event):
        self.settings_return_state = self.fsm.previous_state or 'menu'
        self.fsm.transitions[('settings', CLOSE_SETTINGS)] = self.settings_return_state

    def on_enter_paused(self, event):
        self.audio.pause_music()
        for player in self.players:
            player.stop_moving()

    def on_enter_score(self, event):
        won = getattr(event, 'won', False)
        self.audio.play_music('data/sfx/win.wav' if won else 'data/sfx/boo.wav', force_restart=True)

    def on_enter_playing(self, event):
        if event and event.type == RESUME_GAME:
            self.audio.unpause_music()
            return

        if event and hasattr(event, 'level'):
            self.selected_level = event.level

        self.scroll = [0, 0]
        self.countdown_timer = 3.0

        level_info, default_goal, default_saws = build_level_objects(self, self.selected_level)
        self.scroll_speed = level_info['scroll_speed']
        self.current_bg = self.assets[level_info['bg']]
        self.clouds = Clouds(self.assets[level_info['clouds']], count=6, scale=1.0)
        self.audio.play_music(level_info['music'], force_restart=True)

        self.tilemap = Tilemap(self, tile_size=16)
        self.tilemap.load_tmx(level_info['map'])

        p1_spawn = self.tilemap.spawn_p1 or level_info['p1_spawn']
        p2_spawn = self.tilemap.spawn_p2 or level_info['p2_spawn']
        self.goal_rect = self.tilemap.goal_rect or default_goal
        self.goal_img = pygame.transform.scale(
            self.assets[level_info['goal_img']],
            (self.goal_rect.width, self.goal_rect.height)
        )
        self.saws = self.tilemap.saws if self.tilemap.saws else default_saws

        self.players = [Player(self, p1_spawn, (6, 11), e_type='player1', player_num=1)]
        if self.num_players == 2:
            self.players.append(Player(self, p2_spawn, (6, 11), e_type='player2', player_num=2))

        self.current_leader = None
        self.level_timer = 0.0
    def render_goal(self):
        bob_offset = int(pygame.math.Vector2(0, 2).rotate(pygame.time.get_ticks() * 0.25).y)
        self.display.blit(
            self.goal_img,
            (self.goal_rect.x - int(self.scroll[0]), self.goal_rect.y - int(self.scroll[1]) + bob_offset)
        )

    def render_world_snapshot(self):
        render_scroll = (int(self.scroll[0]), int(self.scroll[1]))
        self.clouds.render(self.display, offset=render_scroll)
        self.tilemap.render(self.display, offset=render_scroll)
        self.render_goal()
        for saw in self.saws:
            saw.render(self.display, offset=render_scroll)
        for player in self.players:
            if player.is_active():
                player.render(self.display, offset=render_scroll)

    def update_player(self, player, render_scroll):
        player.update(self.tilemap)
        player.render(self.display, offset=render_scroll)

        if player.rect().colliderect(self.goal_rect):
            post_event(PLAYER_FINISHED, player=player, time=self.level_timer)
            return

        sx = player.rect().x - render_scroll[0]
        sy = player.rect().y - render_scroll[1]
        hit_saw = any(player.rect().colliderect(saw.rect()) for saw in self.saws)
        hit_death_zone = any(player.rect().colliderect(dz) for dz in self.tilemap.death_zones)

        if (
            sx + player.rect().width < 0
            or sx > self.display.get_width()
            or sy > self.display.get_height()
            or hit_saw
            or hit_death_zone
        ):
            post_event(PLAYER_DIED, player=player)

    def handle_gameplay_event(self, event):
        if event.type == PLAYER_FINISHED:
            event.player.finish(event.time)
        elif event.type == PLAYER_DIED:
            if event.player.die():
                self.audio.play_sfx('death')

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.display.blit(self.current_bg, (0, 0))
            state = self.fsm.state

            if state == 'menu':
                self.clouds.update()
                self.clouds.render(self.display, offset=(0, 0))
                self.ui.render_menu(self.display)

            elif state == 'settings':
                if self.settings_return_state == 'menu':
                    self.clouds.update()
                    self.clouds.render(self.display, offset=(0, 0))
                else:
                    self.render_world_snapshot()
                self.ui.render_settings_menu(self.display)

            elif state == 'playing':
                if self.countdown_timer > 0:
                    self.countdown_timer = max(0.0, self.countdown_timer - dt)
                    self.render_world_snapshot()
                    self.ui.render_hud(self.display)
                    self.ui.render_countdown(self.display, self.countdown_timer)
                else:
                    self.level_timer += dt
                    self.scroll[0] += self.scroll_speed

                    active_players = [p for p in self.players if p.is_active()]
                    if active_players:
                        leader = max(active_players, key=lambda p: p.rect().centerx)
                        if len(active_players) == 2 and self.current_leader is not None and leader != self.current_leader:
                            self.audio.play_sfx('switch')
                        self.current_leader = leader

                        self.scroll[1] += (leader.rect().centery - self.display.get_height() // 2 - self.scroll[1]) / 30
                        half_screen = self.display.get_width() // 2
                        if leader.rect().centerx - self.scroll[0] > half_screen:
                            self.scroll[0] = leader.rect().centerx - half_screen

                    render_scroll = (int(self.scroll[0]), int(self.scroll[1]))
                    self.clouds.update()
                    self.clouds.render(self.display, offset=render_scroll)
                    self.tilemap.render(self.display, offset=render_scroll)
                    self.render_goal()

                    for saw in self.saws:
                        saw.update()
                        saw.render(self.display, offset=render_scroll)

                    for player in self.players:
                        if player.is_active():
                            self.update_player(player, render_scroll)

                    self.ui.render_hud(self.display)

                    if all(p.is_done() for p in self.players):
                        won = any(p.finished for p in self.players)
                        post_event(LEVEL_ENDED, won=won)

            elif state == 'paused':
                self.render_world_snapshot()
                self.ui.render_hud(self.display)
                self.ui.render_pause_menu(self.display)

            elif state == 'score':
                self.render_world_snapshot()
                self.ui.render_score_screen(self.display)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

                self.fsm.trigger(event)
                self.handle_gameplay_event(event)
                # every event is passed to the controls handler for player input
                self.controls.handle_event(event)
            # full screen blit of the scaled display surface to the actual screen
            self.screen.blit(pygame.transform.scale(self.display, self.screen.get_size()), (0, 0))
            pygame.display.flip()
        pygame.quit()

Game().run()
