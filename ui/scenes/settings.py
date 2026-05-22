import pygame
from ui.scenes.base_scene import BaseScene


class SettingsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = [self._director.trad.get_ui_word('fullscreen'), f"{self._director.trad.get_ui_word('langage')} {self._director.trad.get_ui_word('country')}"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

        self.__music_volume = self._director.audio.get_music_volume()
        self.__sfx_volume = self._director.audio.get_sfx_volume()

        self.__music_slider_rect = pygame.Rect(0, 0, 0, 0)
        self.__sfx_slider_rect = pygame.Rect(0, 0, 0, 0)

        self.__drag_music = False
        self.__drag_sfx = False

        self.__music_offset = 0.0
        self.__sfx_offset = 0.0
        self.__music_hovered = False
        self.__sfx_hovered = False

    def set_slider_value(self, slider_rect, mouse_x):
        value = (mouse_x - slider_rect.x) / slider_rect.width
        return max(0.0, min(1.0, value))

    def go_back(self):
        self._director.audio.play_sfx("click")
        if self._director.get_start():
            self._director.change_scene("game")
        else:
            self._director.change_scene("main")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if i == 0:
                        self._utils.toggle_fullscreen()
                    if i == 1:
                        self._director.trad.next_language()
                        self.__btn_labels[0] = self._director.trad.get_ui_word('fullscreen')
                        self.__btn_labels[1] = self._director.trad.get_ui_word('langage')

            if self.__music_slider_rect.collidepoint(event.pos):
                self.__drag_music = True
                self.__music_volume = self.set_slider_value(self.__music_slider_rect, event.pos[0])
                self._director.audio.set_music_volume(self.__music_volume)

            if self.__sfx_slider_rect.collidepoint(event.pos):
                self.__drag_sfx = True
                self.__sfx_volume = self.set_slider_value(self.__sfx_slider_rect, event.pos[0])
                self._director.audio.set_sfx_volume(self.__sfx_volume)
                self._director.audio.play_sfx("click")

            if self._back_rect.collidepoint(event.pos):
                self.go_back()

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.__drag_music = False
            self.__drag_sfx = False

        if event.type == pygame.MOUSEMOTION:
            if self.__drag_music:
                self.__music_volume = self.set_slider_value(self.__music_slider_rect, event.pos[0])
                self._director.audio.set_music_volume(self.__music_volume)
            if self.__drag_sfx:
                self.__sfx_volume = self.set_slider_value(self.__sfx_slider_rect, event.pos[0])
                self._director.audio.set_sfx_volume(self.__sfx_volume)

        if self.nav_key(event, len(self.__btn_labels)):
            self._utils.toggle_fullscreen()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.go_back()

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('settings'))

        cfg = self._ui_config
        w, h = screen.get_size()

        base_x = cfg.margin_left
        slider_w = 320
        slider_h = 8

        label_h = cfg.font_btn.size("A")[1]
        track_offset = label_h + 8
        block_h = track_offset + slider_h // 2 + 12

        start_y = int(h * cfg.spaceTilte)
        step = cfg.btn_h + cfg.spacing
        nb_buttons = len(self.__btn_labels)

        # ── Boutons ──────────────────────────────────────────────────
        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets,
            cfg.font_btn, selected_index=self._selected_index
        )

        # ── Sliders : décalés après les boutons ──────────────────────
        music_y = start_y + step * nb_buttons  # ← clé du fix
        sfx_y = music_y + step

        mx = base_x + self.__music_offset
        sx = base_x + self.__sfx_offset

        self.__music_slider_rect = pygame.Rect(mx + 20, music_y + track_offset, slider_w, slider_h)
        self.__sfx_slider_rect = pygame.Rect(sx + 20, sfx_y + track_offset, slider_w, slider_h)

        track_color = (90, 90, 120)
        fill_color = (255, 255, 255)
        knob_color = (255, 255, 255)

        mouse_pos = pygame.mouse.get_pos()
        anim = cfg.anim_speed
        target = cfg.target_offset

        music_hover_rect = pygame.Rect(base_x + 10, music_y - 5, slider_w + 20, block_h + 10)
        sfx_hover_rect = pygame.Rect(base_x + 10, sfx_y - 5, slider_w + 20, block_h + 10)

        music_hovered = music_hover_rect.collidepoint(mouse_pos)
        sfx_hovered = sfx_hover_rect.collidepoint(mouse_pos)

        if music_hovered and not self.__music_hovered:
            self._director.audio.play_sfx("hover")
        if sfx_hovered and not self.__sfx_hovered:
            self._director.audio.play_sfx("hover")
        self.__music_hovered = music_hovered
        self.__sfx_hovered = sfx_hovered

        self.__music_offset += (target if music_hovered else 0 - self.__music_offset) * anim
        self.__sfx_offset += (target if sfx_hovered else 0 - self.__sfx_offset) * anim

        mx = base_x + self.__music_offset
        sx = base_x + self.__sfx_offset

        slider_colors = (track_color, fill_color, knob_color)

        self.__music_slider_rect = pygame.Rect(mx + 20, music_y + track_offset, slider_w, slider_h)
        self.__draw_slider(screen, cfg, self._director.trad.get_ui_word('music'),
                           self.__music_volume, self.__music_slider_rect, music_hovered, mx, slider_colors)

        self.__sfx_slider_rect = pygame.Rect(sx + 20, sfx_y + track_offset, slider_w, slider_h)
        self.__draw_slider(screen, cfg, "SFX",
                           self.__sfx_volume, self.__sfx_slider_rect, sfx_hovered, sx, slider_colors)

        self.draw_back_btn(screen)

    def __draw_slider(self, screen, cfg, label, volume, slider_rect, hovered, offset_x, colors):
        track_color, fill_color, knob_color = colors
        knob_r = cfg.slider_knob_radius
        slider_h = slider_rect.height
        slider_w = slider_rect.width

        y = slider_rect.y
        x = slider_rect.x

        label_h = cfg.font_btn.size("A")[1]
        track_offset = label_h + 24
        label_y = (y - track_offset) + (cfg.btn_h - label_h) // 2

        text = cfg.font_btn.render(f"{label} : {int(volume * 100)}%", True, cfg.btn_texts_color)
        screen.blit(text, (x, label_y))

        if hovered:
            pygame.draw.rect(screen, (255, 255, 255),
                             pygame.Rect(offset_x + 10, y - 50, slider_w + 20, slider_h + 70), 2, border_radius=10)

        pygame.draw.rect(screen, track_color, slider_rect, border_radius=8)
        fill_w = int(slider_w * volume)
        pygame.draw.rect(screen, fill_color, (x, y, fill_w, slider_h), border_radius=8)
        pygame.draw.circle(screen, knob_color, (x + fill_w, slider_rect.centery), knob_r)