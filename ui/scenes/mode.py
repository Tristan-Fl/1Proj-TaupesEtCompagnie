import pygame
from ui.utils import load_background, draw_background_zoomed
from ui.variable_ui import *

class ModeMenuScene:

    def __init__(self, director):
        self.__director = director
        self.__font_title = pygame.font.Font(None, 90)  # Titre
        self.__font_btn = pygame.font.Font(None, 42)  # Boutons
        self.__bg_image = load_background(self.__director.get_screen())

        self.__ui_config = UIConfig()

        # Zoom pour scenes serré
        self.__ZOOM_TARGET = self.__ui_config.mode_zoom

        # 2 options + BACK séparé
        self.__btn_labels = ["CLASSIC", "CUSTOM"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)  # Animation
        self.__back_offset = 0.0  # Animation BACK
        self.__back_rect = pygame.Rect(0, 0, 0, 0)  # Init vide

    def get_zoom_target(self):
        return self.__ZOOM_TARGET

    def handle_event(self, event):
        # Clic → choix mode ou navigation
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.__btn_labels, self.__btn_rects)):
                if rect.collidepoint(event.pos):
                    if label == "CLASSIC":
                        # Mode classique → scenes joueurs
                        self.__director.game_config = {"mode": "classic"}
                        self.__director.change_scene("players")
                    elif label == "CUSTOM":
                        # Mode custom → plateau personnalisé
                        self.__director.change_scene("custom")
            # Clic BACK
            if self.__back_rect.collidepoint(event.pos):
                self.__director.change_scene("main")

    def update(self):
        pass

    def draw(self, screen):
        # Fond + zoom
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)
        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        w, h = screen.get_size()

        # Titre
        title_surf = self.__font_title.render("GAMEMODE", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        start_y = int(h * self.__ui_config.spaceTilte)

        self.__btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self.__btn_labels):
            base_x = self.__ui_config.margin_left
            y = start_y + i * (self.__ui_config.btn_h + self.__ui_config.spacing)

            # Survol + animation
            hovered = pygame.Rect(base_x + self.__btn_offsets[i], y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse_pos)
            if hovered:
                self.__btn_offsets[i] += (self.__ui_config.target_offset - self.__btn_offsets[i]) * self.__ui_config.anim_speed
            else:
                self.__btn_offsets[i] += (0 - self.__btn_offsets[i]) * self.__ui_config.anim_speed

            x = base_x + self.__btn_offsets[i]
            rect = pygame.Rect(x, y, self.__ui_config.btn_w, self.__ui_config.btn_h)
            self.__btn_rects.append(pygame.Rect(base_x, y, self.__ui_config.btn_w, self.__ui_config.btn_h))

            text_surf = self.__font_btn.render(label, True, (240, 255, 255))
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
        self.__back_rect = pygame.Rect(self.__ui_config.margin_left, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h)
        back_surf = self.__font_btn.render("BACK", True, (240, 255, 255))
        screen.blit(back_surf, back_surf.get_rect(midleft=(back_x + 20, back_y + self.__ui_config.btn_h // 2)))
        if hovered_back:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(back_x, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h), 2, border_radius=10)
