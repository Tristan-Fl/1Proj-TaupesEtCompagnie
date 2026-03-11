import pygame
from .utils import load_background
from .variable_ui import *


class custom_boards_scene:
    ZOOM_TARGET = custom_zoom  # Zoom pour menu serré

    def __init__(self, director):
        self.__director = director
        self.__font_title = pygame.font.Font(None, 90)  # Titre
        self.__font_btn = pygame.font.Font(None, 42)  # Boutons
        self.__bg_image = load_background(self.__director.get_screen())

        self.__board_choices = [3, 4, 5, 6]  # Options plateaux
        # Boutons: "3 BOARDS", "4 BOARDS"...
        self.__btn_labels = [f"{n} BOARDS" for n in self.__board_choices]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)  # Animation
        self.__back_offset = 0.0  # Animation BACK
        self.__back_rect = pygame.Rect(0, 0, 0, 0)  # Init vide

    def handle_event(self, event):
        # Clic → choix nb plateaux ou back
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.__btn_labels, self.__btn_rects)):
                if rect.collidepoint(event.pos):
                    # Mode custom + nb plateaux → menu joueurs
                    n = self.__board_choices[i]
                    self.__director.game_config = {"mode": "custom", "boards": n}
                    from .players_menu import players_scene
                    self.__director.change_scene(players_scene)
            # Clic BACK
            if self.__back_rect.collidepoint(event.pos):
                from .mode_menu import mode_menu_scene
                self.__director.change_scene(mode_menu_scene)

    def update(self):
        pass

    def draw(self, screen):
        # Fond + zoom
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)
        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        w, h = screen.get_size()

        # Titre long
        title_surf = self.__font_title.render("NUMBER OF BOARDS", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        # BOUTONS CENTRÉS: système standard
        btn_w, btn_h = 320, 60
        spacing = 18
        margin_left = 60
        target_offset = 20
        anim_speed = 0.18
        total_h = len(self.__btn_labels) * (btn_h + spacing) - spacing
        start_y = (h - total_h) // 2

        self.__btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self.__btn_labels):
            base_x = margin_left
            y = start_y + i * (btn_h + spacing)

            # Survol + animation décalage
            hovered = pygame.Rect(base_x + self.__btn_offsets[i], y, btn_w, btn_h).collidepoint(mouse_pos)
            if hovered:
                self.__btn_offsets[i] += (target_offset - self.__btn_offsets[i]) * anim_speed
            else:
                self.__btn_offsets[i] += (0 - self.__btn_offsets[i]) * anim_speed

            x = base_x + self.__btn_offsets[i]
            rect = pygame.Rect(x, y, btn_w, btn_h)
            self.__btn_rects.append(pygame.Rect(base_x, y, btn_w, btn_h))

            text_surf = self.__font_btn.render(label, True, (240, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            if hovered:
                pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)

        # BACK fixe bas gauche
        back_y = h - btn_h - 30
        hovered_back = pygame.Rect(margin_left + self.__back_offset, back_y, btn_w, btn_h).collidepoint(mouse_pos)
        if hovered_back:
            self.__back_offset += (target_offset - self.__back_offset) * anim_speed
        else:
            self.__back_offset += (0 - self.__back_offset) * anim_speed

        back_x = margin_left + self.__back_offset
        self.__back_rect = pygame.Rect(margin_left, back_y, btn_w, btn_h)  # Collision fixe
        back_surf = self.__font_btn.render("BACK", True, (240, 255, 255))
        screen.blit(back_surf, back_surf.get_rect(midleft=(back_x + 20, back_y + btn_h // 2)))
        if hovered_back:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(back_x, back_y, btn_w, btn_h), 2, border_radius=10)
