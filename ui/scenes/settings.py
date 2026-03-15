import pygame
from ui.utils import load_background, draw_background_zoomed
from ui.variable_ui import UIConfig


class SettingsScene:
    def __init__(self, director):
        self.__director = director
        self.__font_title = pygame.font.Font(None, 90)
        self.__font_btn = pygame.font.Font(None, 42)
        self.__font = pygame.font.Font(None, 32)
        self.__bg_image = load_background(self.__director.get_screen())

        # État plein écran
        self.__is_fullscreen = getattr(self.__director, 'fullscreen', False)

        self.__ui_config = UIConfig()
        self.__ZOOM_TARGET = self.__ui_config.settigs_zoom

        # BACK retiré
        self.__btn_labels = ["FULLSCREEN"]
        self.__btn_rects = []
        # Animation décalage
        self.__btn_offsets = [0.0] * len(self.__btn_labels)
        # Animation BACK
        self.__back_offset = 0.0
        self.__back_rect = pygame.Rect(0, 0, 0, 0)

    # Bascule plein écran + redimensionne écran
    def toggle_fullscreen(self):
        self.__is_fullscreen = not self.__is_fullscreen
        self.__director.fullscreen = self.__is_fullscreen
        if self.__is_fullscreen:
            self.__director.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            # Résolution fixe
            self.__director.screen = pygame.display.set_mode((1200, 700))
        # Rafraîchit fond
        self.__bg_image = load_background(self.__director.screen)

    def handle_event(self, event):
        # Clic sur bouton
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if label == "FULLSCREEN":
                        self.toggle_fullscreen()
            # Clic BACK
            if self.__back_rect.collidepoint(event.pos):
                self.__director.change_scene("main")

    def get_zoom_target(self):
        return self.__ZOOM_TARGET

    def update(self):
        pass

    def draw(self, screen):
        # Fond adaptatif + zoom
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)
        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        w, h = screen.get_size()

        # Titre gauche haut
        title_surf = self.__font_title.render("SETTINGS", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        # Options statiques (langue/volume - placeholders)
        opt_texts = ["Language : Français", "Volume : 75%"]
        for i, text in enumerate(opt_texts):
            txt_surf = self.__font.render(text, True, (200, 220, 255))
            screen.blit(txt_surf, (60, int(h * 0.35) + i * 50))

        start_y = int(h * 0.55)

        self.__btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self.__btn_labels):
            base_x = self.__ui_config.margin_left
            y = start_y + i * (self.__ui_config.btn_h + self.__ui_config.spacing)

            # Survol + animation décalage
            hovered = pygame.Rect(base_x + self.__btn_offsets[i], y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse_pos)
            if hovered:
                self.__btn_offsets[i] += (self.__ui_config.target_offset - self.__btn_offsets[i]) * self.__ui_config.anim_speed
            else:
                self.__btn_offsets[i] += (0 - self.__btn_offsets[i]) * self.__ui_config.anim_speed

            x = base_x + self.__btn_offsets[i]
            rect = pygame.Rect(x, y, self.__ui_config.btn_w, self.__ui_config.btn_h)
            self.__btn_rects.append(pygame.Rect(base_x, y, self.__ui_config.btn_w, self.__ui_config.btn_h))  # Collision fixe

            # Label dynamique FULLSCREEN (ON/OFF + couleur)
            if label == "FULLSCREEN":
                fs_state = "ON" if self.__is_fullscreen else "OFF"
                display_label = f"FULLSCREEN : {fs_state}"
                color = (100, 255, 100) if self.__is_fullscreen else (255, 100, 100)
            else:
                display_label = label
                color = (240, 255, 255)

            text_surf = self.__font_btn.render(display_label, True, color)
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            if hovered:
                pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)

        # BACK fixe bas gauche
        back_y = h - self.__ui_config.btn_h - 30
        hovered_back = pygame.Rect(self.__ui_config.margin_left + self.__back_offset, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse_pos)
        if hovered_back:
            self.__back_offset += (self.__ui_config.target_offset - self.__back_offset) * self.__ui_config.anim_speed
        else:
            self.__back_offset += (0 - self.__back_offset) * self.__ui_config.anim_speed

        back_x = self.__ui_config.margin_left + self.__back_offset
        self.__back_rect = pygame.Rect(self.__ui_config.margin_left, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h)  # Collision fixe
        back_surf = self.__font_btn.render("BACK", True, (240, 255, 255))
        screen.blit(back_surf, back_surf.get_rect(midleft=(back_x + 20, back_y + self.__ui_config.btn_h // 2)))
        if hovered_back:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(back_x, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h), 2, border_radius=10)
