import pygame
from ui.scenes.base_scene import BaseScene


class SettingsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = ["FULLSCREEN"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

        self.__music_volume = self._director.audio.get_music_volume()
        self.__sfx_volume = self._director.audio.get_sfx_volume()

        self.__music_slider_rect = pygame.Rect(0, 0, 0, 0)
        self.__sfx_slider_rect = pygame.Rect(0, 0, 0, 0)

        self.__drag_music = False
        self.__drag_sfx = False

    def set_slider_value(self, slider_rect, mouse_x):
        value = (mouse_x - slider_rect.x) / slider_rect.width
        return max(0.0, min(1.0, value))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if i == 0:
                        self._utils.toggle_fullscreen()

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
                self._director.audio.play_sfx("click")
                if self._director.get_start():
                    self._director.change_scene("game")
                else:
                    self._director.change_scene("main")

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.__drag_music = False
            self.__drag_sfx = False

        elif event.type == pygame.MOUSEMOTION:
            if self.__drag_music:
                self.__music_volume = self.set_slider_value(self.__music_slider_rect, event.pos[0])
                self._director.audio.set_music_volume(self.__music_volume)

            if self.__drag_sfx:
                self.__sfx_volume = self.set_slider_value(self.__sfx_slider_rect, event.pos[0])
                self._director.audio.set_sfx_volume(self.__sfx_volume)

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "SETTINGS")

        _, self.__btn_rects = self._utils.display_btn(
            screen,
            self.__btn_labels,
            self.__btn_offsets,
            self._ui_config.font_btn
        )

        cfg = self._ui_config
        w, h = screen.get_size()

        base_x = cfg.margin_left
        slider_w = 320
        slider_h = 8
        knob_r = 12

        music_y = int(h * 0.45)
        sfx_y = int(h * 0.58)

        self.__music_slider_rect = pygame.Rect(base_x, music_y, slider_w, slider_h)
        self.__sfx_slider_rect = pygame.Rect(base_x, sfx_y, slider_w, slider_h)

        label_color = (240, 255, 255)
        track_color = (90, 90, 120)
        fill_color = (255, 255, 255)
        knob_color = (255, 210, 80)

        music_label = self._ui_config.font_btn.render(
            f"MUSIC : {int(self.__music_volume * 100)}%", True, label_color
        )
        screen.blit(music_label, (base_x, music_y - 40))

        pygame.draw.rect(screen, track_color, self.__music_slider_rect, border_radius=8)
        music_fill_w = int(self.__music_slider_rect.width * self.__music_volume)
        pygame.draw.rect(
            screen,
            fill_color,
            (self.__music_slider_rect.x, self.__music_slider_rect.y, music_fill_w, slider_h),
            border_radius=8
        )
        music_knob_x = self.__music_slider_rect.x + music_fill_w
        music_knob_y = self.__music_slider_rect.centery
        pygame.draw.circle(screen, knob_color, (music_knob_x, music_knob_y), knob_r)

        sfx_label = self._ui_config.font_btn.render(
            f"SFX : {int(self.__sfx_volume * 100)}%", True, label_color
        )
        screen.blit(sfx_label, (base_x, sfx_y - 40))

        pygame.draw.rect(screen, track_color, self.__sfx_slider_rect, border_radius=8)
        sfx_fill_w = int(self.__sfx_slider_rect.width * self.__sfx_volume)
        pygame.draw.rect(
            screen,
            fill_color,
            (self.__sfx_slider_rect.x, self.__sfx_slider_rect.y, sfx_fill_w, slider_h),
            border_radius=8
        )
        sfx_knob_x = self.__sfx_slider_rect.x + sfx_fill_w
        sfx_knob_y = self.__sfx_slider_rect.centery
        pygame.draw.circle(screen, knob_color, (sfx_knob_x, sfx_knob_y), knob_r)

        self.draw_back_btn(screen)