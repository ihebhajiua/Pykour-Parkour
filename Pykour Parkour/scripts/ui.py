import pygame
import math
from scripts.events import (
    START_LEVEL, RESUME_GAME, OPEN_SETTINGS, CLOSE_SETTINGS, RETURN_MENU, post_event
)

class UIManager:
    def __init__(self, game):
        self.game = game

        self.font_tiny = pygame.font.SysFont("arial", 13, bold=True)
        self.font_small = pygame.font.SysFont("arial", 16, bold=True)
        self.font_large = pygame.font.SysFont("arial", 30, bold=True)
        self.font_title = pygame.font.SysFont("arial", 38, bold=True)
        self.font_huge = pygame.font.SysFont("arial", 52, bold=True)

        self.menu_cursor = 1          # 0 = Mode, 1 = Lvl 1, 2 = Lvl 2, 3 = Lvl 3, 4 = Settings
        self.settings_cursor = 0      # 0 = Resolution, 1 = Volume, 2 = Back
        self.dragging_volume = False

        self.menu_rects = {}
        self.settings_rects = {}
        self.pause_rects = {}
        self.score_rects = {}

    def set_volume_from_mouse(self, mouse_x):
        if 'vol_bar' in self.settings_rects:
            bar = self.settings_rects['vol_bar']
            ratio = (mouse_x - bar.x) / bar.width
            self.game.audio.set_volume(ratio)

    def render_menu(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((10, 15, 25, 160))
        surface.blit(overlay, (0, 0))

        cx = surface.get_width() // 2
        mouse_pos = self.game.get_mouse_pos()
        self.menu_rects = {}

        # Big centered title at the top middle
        title_text = "PYKOUR PARKOUR"
        shadow_surf = self.font_title.render(title_text, True, (10, 15, 25))
        title_surf = self.font_title.render(title_text, True, (0, 230, 140))
        surface.blit(shadow_surf, (cx - shadow_surf.get_width() // 2 + 2, 16))
        surface.blit(title_surf, (cx - title_surf.get_width() // 2, 14))

        mode_rect = pygame.Rect(cx - 105, 66, 210, 24)
        self.menu_rects['mode'] = mode_rect
        if mode_rect.collidepoint(mouse_pos):
            self.menu_cursor = 0

        mode_selected = (self.menu_cursor == 0)
        mode_text = "MODE: < 1 PLAYER >" if self.game.num_players == 1 else "MODE: < 2 PLAYERS >"
        pygame.draw.rect(surface, (70, 130, 255) if mode_selected else (35, 45, 65), mode_rect, border_radius=5)
        pygame.draw.rect(surface, (255, 255, 255) if mode_selected else (100, 120, 150), mode_rect, 1, border_radius=5)
        mode_surf = self.font_tiny.render(mode_text, True, (10, 15, 25) if mode_selected else (230, 240, 255))
        surface.blit(mode_surf, (cx - mode_surf.get_width() // 2, mode_rect.y + 4))

        menu_items = [
            ('level_1', "LEVEL 1"),
            ('level_2', "LEVEL 2"),
            ('level_3', "LEVEL 3"),
            ('settings', "SETTINGS"),
        ]
        for i, (key, item_label) in enumerate(menu_items):
            idx = i + 1
            btn_rect = pygame.Rect(cx - 85, 98 + i * 30, 170, 24)
            self.menu_rects[key] = btn_rect
            if btn_rect.collidepoint(mouse_pos):
                self.menu_cursor = idx
                if i < 3:
                    self.game.selected_level = i + 1

            is_selected = (self.menu_cursor == idx)
            bg_color = ((255, 215, 0) if is_selected else (55, 50, 40)) if key == 'settings' else ((0, 200, 120) if is_selected else (35, 45, 65))
            border_color = (255, 255, 255) if is_selected else (100, 120, 150)
            text_color = (10, 15, 25) if is_selected else (220, 220, 220)

            pygame.draw.rect(surface, bg_color, btn_rect, border_radius=5)
            pygame.draw.rect(surface, border_color, btn_rect, 1, border_radius=5)

            label = f"> {item_label} <" if is_selected else item_label
            lvl_surf = self.font_tiny.render(label, True, text_color)
            surface.blit(lvl_surf, (cx - lvl_surf.get_width() // 2, btn_rect.y + 4))

        if self.game.num_players == 1:
            p1_ctrl = self.font_tiny.render("P1: A/D Move | W/SPACE Jump", True, (255, 255, 255))
            surface.blit(p1_ctrl, (cx - p1_ctrl.get_width() // 2, 232))
        else:
            p1_ctrl = self.font_tiny.render("P1: A/D Move | W/SPACE Jump", True, (255, 255, 255))
            p2_ctrl = self.font_tiny.render("P2: Arrows Move | UP Arrow Jump", True, (255, 255, 255))
            surface.blit(p1_ctrl, (cx - p1_ctrl.get_width() // 2, 226))
            surface.blit(p2_ctrl, (cx - p2_ctrl.get_width() // 2, 246))

        start_surf = self.font_small.render("Click or Press ENTER to Start", True, (255, 215, 0))
        surface.blit(start_surf, (cx - start_surf.get_width() // 2, 294))
    def render_settings_menu(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((10, 15, 25, 215))
        surface.blit(overlay, (0, 0))

        cx = surface.get_width() // 2
        mouse_pos = self.game.get_mouse_pos()
        self.settings_rects = {}

        title_surf = self.font_large.render("SETTINGS", True, (0, 230, 140))
        surface.blit(title_surf, (cx - title_surf.get_width() // 2, 32))

        res_rect = pygame.Rect(cx - 160, 98, 320, 30)
        self.settings_rects['res'] = res_rect
        if res_rect.collidepoint(mouse_pos):
            self.settings_cursor = 0

        res_selected = (self.settings_cursor == 0)
        res_color = (255, 215, 0) if res_selected else (220, 220, 220)
        res_name = self.game.res_options[self.game.res_index]['name']
        res_label = self.font_small.render(f"RESOLUTION:  < {res_name} >", True, res_color)
        surface.blit(res_label, (cx - res_label.get_width() // 2, 105))

        bar_w, bar_h = 220, 18
        bar_x = cx - bar_w // 2
        bar_y = 188
        vol_area = pygame.Rect(bar_x - 10, 155, bar_w + 20, 58)
        bar_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_h)
        self.settings_rects['vol_area'] = vol_area
        self.settings_rects['vol_bar'] = bar_rect

        if vol_area.collidepoint(mouse_pos) or self.dragging_volume:
            self.settings_cursor = 1

        vol = self.game.audio.volume
        vol_selected = (self.settings_cursor == 1)
        vol_color = (255, 215, 0) if vol_selected else (220, 220, 220)
        vol_pct = int(round(vol * 100))
        vol_label = self.font_small.render(f"SOUND VOLUME:  {vol_pct}%", True, vol_color)
        surface.blit(vol_label, (cx - vol_label.get_width() // 2, 160))

        pygame.draw.rect(surface, (35, 45, 65), bar_rect, border_radius=4)
        fill_w = int(bar_w * vol)
        if fill_w > 0:
            fill_color = (0, 230, 140) if vol_selected else (0, 175, 110)
            pygame.draw.rect(surface, fill_color, (bar_x, bar_y, fill_w, bar_h), border_radius=4)
        border_col = (255, 215, 0) if vol_selected else (140, 160, 190)
        pygame.draw.rect(surface, border_col, bar_rect, 2, border_radius=4)

        back_rect = pygame.Rect(cx - 70, 238, 140, 28)
        self.settings_rects['back'] = back_rect
        if back_rect.collidepoint(mouse_pos):
            self.settings_cursor = 2

        back_selected = (self.settings_cursor == 2)
        pygame.draw.rect(surface, (0, 200, 120) if back_selected else (35, 45, 65), back_rect, border_radius=5)
        pygame.draw.rect(surface, (255, 255, 255) if back_selected else (100, 120, 150), back_rect, 1, border_radius=5)
        back_surf = self.font_small.render("> BACK <" if back_selected else "BACK", True, (10, 15, 25) if back_selected else (220, 220, 220))
        surface.blit(back_surf, (cx - back_surf.get_width() // 2, back_rect.y + 5))

        hint_surf = self.font_tiny.render("Click / Drag Bar or Use Arrows | ESC Back", True, (170, 190, 210))
        surface.blit(hint_surf, (cx - hint_surf.get_width() // 2, 305))
    def render_hud(self, surface):
        g = self.game
        p1 = g.players[0]
        if len(g.players) == 1:
            p1_status = f"TIME: {p1.finish_time:.2f}s" if p1.finished else ("DEAD" if not p1.alive else f"TIME: {g.level_timer:.1f}s")
            p1_surf = self.font_small.render(p1_status, True, (255, 255, 255))
            surface.blit(p1_surf, (12, 10))
        else:
            p2 = g.players[1]
            p1_status = f"P1: {p1.finish_time:.2f}s" if p1.finished else ("P1: DEAD" if not p1.alive else f"P1: {g.level_timer:.1f}s")
            p2_status = f"P2: {p2.finish_time:.2f}s" if p2.finished else ("P2: DEAD" if not p2.alive else f"P2: {g.level_timer:.1f}s")
            p1_surf = self.font_small.render(p1_status, True, (255, 255, 255))
            p2_surf = self.font_small.render(p2_status, True, (255, 255, 255))
            surface.blit(p1_surf, (12, 10))
            surface.blit(p2_surf, (surface.get_width() - p2_surf.get_width() - 12, 10))

    def render_countdown(self, surface, timer):
        count_num = math.ceil(timer)
        text = str(count_num) if count_num > 0 else "GO!"
        cx, cy = surface.get_width() // 2, surface.get_height() // 2
        shadow_surf = self.font_huge.render(text, True, (10, 15, 25))
        count_surf = self.font_huge.render(text, True, (255, 215, 0))
        surface.blit(shadow_surf, (cx - shadow_surf.get_width() // 2 + 2, cy - shadow_surf.get_height() // 2 + 2))
        surface.blit(count_surf, (cx - count_surf.get_width() // 2, cy - count_surf.get_height() // 2))

    def render_pause_menu(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((10, 15, 25, 190))
        surface.blit(overlay, (0, 0))

        cx = surface.get_width() // 2
        mouse_pos = self.game.get_mouse_pos()
        self.pause_rects = {}

        title_surf = self.font_large.render("PAUSED", True, (255, 215, 0))
        surface.blit(title_surf, (cx - title_surf.get_width() // 2, 48))

        buttons = [
            ('resume', "RESUME (P)", (0, 200, 120)),
            ('settings', "SETTINGS (S)", (255, 215, 0)),
            ('restart', "RESTART LEVEL (R)", (100, 190, 255)),
            ('menu', "MAIN MENU (M)", (255, 120, 120)),
        ]
        for i, (key, label, active_col) in enumerate(buttons):
            rect = pygame.Rect(cx - 105, 112 + i * 38, 210, 28)
            self.pause_rects[key] = rect
            hovered = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, active_col if hovered else (35, 45, 65), rect, border_radius=5)
            pygame.draw.rect(surface, (255, 255, 255) if hovered else (100, 120, 150), rect, 1, border_radius=5)
            txt = self.font_small.render(label, True, (10, 15, 25) if hovered else (235, 235, 235))
            surface.blit(txt, (cx - txt.get_width() // 2, rect.y + 5))

    def render_score_screen(self, surface):
        g = self.game
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((10, 15, 25, 210))
        surface.blit(overlay, (0, 0))

        cx = surface.get_width() // 2
        mouse_pos = g.get_mouse_pos()
        self.score_rects = {}
        p1 = g.players[0]

        if len(g.players) == 1:
            if p1.finished:
                title_text, title_color = "LEVEL COMPLETE!", (0, 230, 140)
                time_str = f"Completion Time: {p1.finish_time:.2f}s"
            else:
                title_text, title_color = "GAME OVER", (255, 110, 110)
                time_str = f"Survived Time: {g.level_timer:.2f}s"
            title_surf = self.font_large.render(title_text, True, title_color)
            time_surf = self.font_small.render(time_str, True, (255, 255, 255))
            surface.blit(title_surf, (cx - title_surf.get_width() // 2, 58))
            surface.blit(time_surf, (cx - time_surf.get_width() // 2, 125))
        else:
            p2 = g.players[1]
            if p1.finished and p2.finished:
                winner_text = "PLAYER 1 WINS!" if p1.finish_time < p2.finish_time else "PLAYER 2 WINS!"
            elif p1.finished:
                winner_text = "PLAYER 1 WINS!"
            elif p2.finished:
                winner_text = "PLAYER 2 WINS!"
            else:
                winner_text = "BOTH PLAYERS DIED!"

            p1_str = f"Player 1: {p1.finish_time:.2f}s" if p1.finished else "Player 1: Died"
            p2_str = f"Player 2: {p2.finish_time:.2f}s" if p2.finished else "Player 2: Died"
            title_surf = self.font_large.render(winner_text, True, (255, 215, 0))
            p1_surf = self.font_small.render(p1_str, True, (255, 255, 255))
            p2_surf = self.font_small.render(p2_str, True, (255, 255, 255))
            surface.blit(title_surf, (cx - title_surf.get_width() // 2, 52))
            surface.blit(p1_surf, (cx - p1_surf.get_width() // 2, 115))
            surface.blit(p2_surf, (cx - p2_surf.get_width() // 2, 148))

        retry_rect = pygame.Rect(cx - 105, 205, 210, 28)
        menu_rect = pygame.Rect(cx - 105, 245, 210, 28)
        self.score_rects['retry'] = retry_rect
        self.score_rects['menu'] = menu_rect

        for rect, label, col in [
            (retry_rect, "PLAY AGAIN (SPACE)", (0, 200, 120)),
            (menu_rect, "MAIN MENU (M)", (255, 160, 160)),
        ]:
            hovered = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, col if hovered else (35, 45, 65), rect, border_radius=5)
            pygame.draw.rect(surface, (255, 255, 255) if hovered else (100, 120, 150), rect, 1, border_radius=5)
            txt = self.font_small.render(label, True, (10, 15, 25) if hovered else (235, 235, 235))
            surface.blit(txt, (cx - txt.get_width() // 2, rect.y + 5))
    def handle_mouse_event(self, event):
        g = self.game
        state = g.fsm.state

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mpos = g.get_mouse_pos()
            if state == 'menu':
                if self.menu_rects.get('mode') and self.menu_rects['mode'].collidepoint(mpos):
                    g.num_players = 1 if g.num_players == 2 else 2
                    g.audio.play_sfx('switch')
                elif self.menu_rects.get('level_1') and self.menu_rects['level_1'].collidepoint(mpos):
                    post_event(START_LEVEL, level=1)
                elif self.menu_rects.get('level_2') and self.menu_rects['level_2'].collidepoint(mpos):
                    post_event(START_LEVEL, level=2)
                elif self.menu_rects.get('level_3') and self.menu_rects['level_3'].collidepoint(mpos):
                    post_event(START_LEVEL, level=3)
                elif self.menu_rects.get('settings') and self.menu_rects['settings'].collidepoint(mpos):
                    self.settings_cursor = 0
                    post_event(OPEN_SETTINGS)

            elif state == 'settings':
                if self.settings_rects.get('res') and self.settings_rects['res'].collidepoint(mpos):
                    g.res_index = (g.res_index + 1) % len(g.res_options)
                    g.apply_resolution()
                elif self.settings_rects.get('vol_area') and self.settings_rects['vol_area'].collidepoint(mpos):
                    self.dragging_volume = True
                    self.set_volume_from_mouse(mpos[0])
                elif self.settings_rects.get('back') and self.settings_rects['back'].collidepoint(mpos):
                    self.dragging_volume = False
                    post_event(CLOSE_SETTINGS)

            elif state == 'paused':
                if self.pause_rects.get('resume') and self.pause_rects['resume'].collidepoint(mpos):
                    post_event(RESUME_GAME)
                elif self.pause_rects.get('settings') and self.pause_rects['settings'].collidepoint(mpos):
                    self.settings_cursor = 0
                    post_event(OPEN_SETTINGS)
                elif self.pause_rects.get('restart') and self.pause_rects['restart'].collidepoint(mpos):
                    post_event(START_LEVEL, level=g.selected_level)
                elif self.pause_rects.get('menu') and self.pause_rects['menu'].collidepoint(mpos):
                    post_event(RETURN_MENU)

            elif state == 'score':
                if self.score_rects.get('retry') and self.score_rects['retry'].collidepoint(mpos):
                    post_event(START_LEVEL, level=g.selected_level)
                elif self.score_rects.get('menu') and self.score_rects['menu'].collidepoint(mpos):
                    post_event(RETURN_MENU)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging_volume:
                self.dragging_volume = False
                g.audio.play_sfx('switch')

        elif event.type == pygame.MOUSEMOTION:
            if state == 'settings' and self.dragging_volume:
                self.set_volume_from_mouse(g.get_mouse_pos()[0])
    def handle_menu_keydown(self, event):
        g = self.game
        state = g.fsm.state

        if state == 'menu':
            if event.key in (pygame.K_UP, pygame.K_w):
                self.menu_cursor = (self.menu_cursor - 1) % 5
                if 1 <= self.menu_cursor <= 3:
                    g.selected_level = self.menu_cursor
            elif event.key == pygame.K_DOWN:
                self.menu_cursor = (self.menu_cursor + 1) % 5
                if 1 <= self.menu_cursor <= 3:
                    g.selected_level = self.menu_cursor
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d) and self.menu_cursor == 0:
                g.num_players = 1 if g.num_players == 2 else 2
                g.audio.play_sfx('switch')
            elif event.key == pygame.K_s:
                self.settings_cursor = 0
                post_event(OPEN_SETTINGS)
            elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                lvl = int(event.unicode)
                self.menu_cursor = lvl
                g.selected_level = lvl
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.menu_cursor == 0:
                    g.num_players = 1 if g.num_players == 2 else 2
                    g.audio.play_sfx('switch')
                elif self.menu_cursor == 4:
                    self.settings_cursor = 0
                    post_event(OPEN_SETTINGS)
                else:
                    post_event(START_LEVEL, level=self.menu_cursor)
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                exit()

        elif state == 'settings':
            if event.key in (pygame.K_UP, pygame.K_w):
                self.settings_cursor = (self.settings_cursor - 1) % 3
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.settings_cursor = (self.settings_cursor + 1) % 3
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                if self.settings_cursor == 0:
                    g.res_index = (g.res_index - 1) % len(g.res_options)
                    g.apply_resolution()
                elif self.settings_cursor == 1:
                    g.audio.set_volume(g.audio.volume - 0.1)
                    g.audio.play_sfx('switch')
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                if self.settings_cursor == 0:
                    g.res_index = (g.res_index + 1) % len(g.res_options)
                    g.apply_resolution()
                elif self.settings_cursor == 1:
                    g.audio.set_volume(g.audio.volume + 0.1)
                    g.audio.play_sfx('switch')
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.settings_cursor == 0:
                    g.res_index = (g.res_index + 1) % len(g.res_options)
                    g.apply_resolution()
                elif self.settings_cursor == 2:
                    self.dragging_volume = False
                    post_event(CLOSE_SETTINGS)
            elif event.key == pygame.K_ESCAPE:
                self.dragging_volume = False
                post_event(CLOSE_SETTINGS)

        elif state == 'paused':
            if event.key in (pygame.K_p, pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
                post_event(RESUME_GAME)
            elif event.key == pygame.K_s:
                self.settings_cursor = 0
                post_event(OPEN_SETTINGS)
            elif event.key == pygame.K_r:
                post_event(START_LEVEL, level=g.selected_level)
            elif event.key == pygame.K_m:
                post_event(RETURN_MENU)

        elif state == 'score':
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                post_event(START_LEVEL, level=g.selected_level)
            elif event.key == pygame.K_m:
                post_event(RETURN_MENU)
