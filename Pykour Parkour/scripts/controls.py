import pygame
from scripts.events import PAUSE_GAME, post_event

class ControlsHandler:
    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        g = self.game
        g.ui.handle_mouse_event(event)

        if event.type == pygame.KEYDOWN:
            if g.fsm.is_state('playing'):
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    post_event(PAUSE_GAME)
                elif g.countdown_timer <= 0:
                    p1 = g.players[0]
                    if event.key == pygame.K_a:
                        p1.set_move_left(True)
                    elif event.key == pygame.K_d:
                        p1.set_move_right(True)
                    elif event.key in (pygame.K_SPACE, pygame.K_w) and p1.is_active():
                        if p1.jump():
                            g.audio.play_sfx('jump')

                    if len(g.players) > 1:
                        p2 = g.players[1]
                        if event.key == pygame.K_LEFT:
                            p2.set_move_left(True)
                        elif event.key == pygame.K_RIGHT:
                            p2.set_move_right(True)
                        elif event.key == pygame.K_UP and p2.is_active():
                            if p2.jump():
                                g.audio.play_sfx('jump')
            else:
                g.ui.handle_menu_keydown(event)

        elif event.type == pygame.KEYUP and g.players:
            p1 = g.players[0]
            if event.key == pygame.K_a:
                p1.set_move_left(False)
            elif event.key == pygame.K_d:
                p1.set_move_right(False)

            if len(g.players) > 1:
                p2 = g.players[1]
                if event.key == pygame.K_LEFT:
                    p2.set_move_left(False)
                elif event.key == pygame.K_RIGHT:
                    p2.set_move_right(False)
