import pygame
from .utils import load_background
from .variable_ui import *


class versions_scene:
    ZOOM_TARGET = version_zoom

    def __init__(self, director):
        self.__director = director  # Gestionnaire scènes
        self.__font_title = pygame.font.Font(None, 90)  # Titre gros
        self.__font_btn = pygame.font.Font(None, 42)  # Boutons moyens
        self.__bg_image = load_background(self.__director.get_screen())

        # 3 boutons: LOCAL/NETWORK/VS AI
        self.__btn_labels = ["LOCAL", "NETWORK", "VS AI"]
        self.__btn_rects = []  # Rectangles collision (recalculés)
        self.__btn_offsets = [0.0] * len(self.__btn_labels)  # Décalage animation
        self.__back_offset = 0.0  # Animation BACK
        self.__back_rect = pygame.Rect(0, 0, 0, 0)  # Init vide

    def handle_event(self, event):
        # Clic gauche sur bouton → action selon label
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.__btn_labels, self.__btn_rects)):
                if rect.collidepoint(event.pos):
                    # Sauvegarde version choisie (local/network/vsai)
                    self.__director.game_config["version"] = label.lower()
                    if self.__director.game_config.get("mode") == "classic":
                        from .orientation_menu import orientation_scene
                        self.__director.change_scene(orientation_scene)
                    else:
                        from .loading import loading_scene
                        self.__director.change_scene(loading_scene)
            # Clic BACK
            if self.__back_rect.collidepoint(event.pos):
                from .players_menu import players_scene
                self.__director.change_scene(players_scene)

    def update(self):
        pass  # Pas d'animation continue

    def draw(self, screen):
        # Adapte fond + zoom
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)
        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        w, h = screen.get_size()

        # Titre à gauche haut
        title_surf = self.__font_title.render("VERSION", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        start_y = int(h * spaceTilte)

        self.__btn_rects = []  # Reset rectangles collision
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self.__btn_labels):
            base_x = margin_left
            y = start_y + i * (btn_h + spacing)

            # Test survol (position animée)
            hovered_rect = pygame.Rect(base_x + self.__btn_offsets[i], y, btn_w, btn_h)
            hovered = hovered_rect.collidepoint(mouse_pos)

            # Animation décalage (vient/décale au survol)
            if hovered:
                self.__btn_offsets[i] += (target_offset - self.__btn_offsets[i]) * anim_speed
            else:
                self.__btn_offsets[i] += (0 - self.__btn_offsets[i]) * anim_speed

            # Position finale + collision (base fixe)
            x = base_x + self.__btn_offsets[i]
            rect = pygame.Rect(x, y, btn_w, btn_h)
            self.__btn_rects.append(pygame.Rect(base_x, y, btn_w, btn_h))  # Collision fixe

            # Texte bouton (gauche +20px)
            text_surf = self.__font_btn.render(label, True, (240, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            # Bordure blanche au survol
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
