import pygame
from .utils import load_background


class players_scene:
    ZOOM_TARGET = 1.85  # Zoom serré pour boutons

    def __init__(self, director):
        self.director = director
        self._font_title = pygame.font.Font(None, 90)  # Titre
        self._font_btn = pygame.font.Font(None, 42)  # Boutons
        self._bg_image = load_background(self.director.screen)

        self._player_choices = [2, 3, 4]  # Options joueurs
        # Boutons: "2 PLAYERS", "3 PLAYERS", "4 PLAYERS"
        self._btn_labels = [f"{n} PLAYERS" for n in self._player_choices]
        self._btn_rects = []
        self._btn_offsets = [0.0] * len(self._btn_labels)  # Animation
        self._back_offset = 0.0  # Animation BACK
        self._back_rect = pygame.Rect(0, 0, 0, 0)  # Init vide

    def handle_event(self, event):
        # Clic → choix joueurs ou back
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self._btn_labels, self._btn_rects)):
                if rect.collidepoint(event.pos):
                    # Sauvegarde nb joueurs → menu versions
                    n = self._player_choices[i]
                    self.director.game_config["players"] = n
                    from .version_menu import versions_scene
                    self.director.change_scene(versions_scene)
            # Clic BACK
            if self._back_rect.collidepoint(event.pos):
                # Navigation inverse selon mode
                if self.director.game_config.get("mode") == "classic":
                    from .mode_menu import mode_menu_scene
                    self.director.change_scene(mode_menu_scene)
                else:
                    from .custom_menu import custom_boards_scene
                    self.director.change_scene(custom_boards_scene)

    def update(self):
        pass

    def draw(self, screen):
        # Fond adaptatif + zoom
        if self._bg_image.get_size() != screen.get_size():
            self._bg_image = load_background(screen)
        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self._bg_image, self.director.current_zoom)

        w, h = screen.get_size()

        # Titre gauche haut
        title_surf = self._font_title.render("PLAYERS", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        # GEOMETRIE BOUTONS: centrés verticalement
        btn_w, btn_h = 320, 60
        spacing = 18
        margin_left = 60
        target_offset = 20
        anim_speed = 0.18
        total_h = len(self._btn_labels) * (btn_h + spacing) - spacing
        start_y = (h - total_h) // 2

        self._btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self._btn_labels):
            base_x = margin_left
            y = start_y + i * (btn_h + spacing)

            # Survol + animation décalage
            hovered = pygame.Rect(base_x + self._btn_offsets[i], y, btn_w, btn_h).collidepoint(mouse_pos)
            if hovered:
                self._btn_offsets[i] += (target_offset - self._btn_offsets[i]) * anim_speed
            else:
                self._btn_offsets[i] += (0 - self._btn_offsets[i]) * anim_speed

            x = base_x + self._btn_offsets[i]
            rect = pygame.Rect(x, y, btn_w, btn_h)
            self._btn_rects.append(pygame.Rect(base_x, y, btn_w, btn_h))  # Collision fixe

            # Texte bouton
            text_surf = self._font_btn.render(label, True, (240, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            if hovered:
                pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)

        # BACK fixe bas gauche
        back_y = h - btn_h - 30
        hovered_back = pygame.Rect(margin_left + self._back_offset, back_y, btn_w, btn_h).collidepoint(mouse_pos)
        if hovered_back:
            self._back_offset += (target_offset - self._back_offset) * anim_speed
        else:
            self._back_offset += (0 - self._back_offset) * anim_speed

        back_x = margin_left + self._back_offset
        self._back_rect = pygame.Rect(margin_left, back_y, btn_w, btn_h)  # Collision fixe
        back_surf = self._font_btn.render("BACK", True, (240, 255, 255))
        screen.blit(back_surf, back_surf.get_rect(midleft=(back_x + 20, back_y + btn_h // 2)))
        if hovered_back:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(back_x, back_y, btn_w, btn_h), 2, border_radius=10)
