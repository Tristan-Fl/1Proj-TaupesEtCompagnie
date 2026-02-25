import pygame
from .utils import load_background


class versions_scene:
    ZOOM_TARGET = 1.95  # Zoom plus serré pour cette scène

    def __init__(self, director):
        self.director = director  # Gestionnaire scènes
        self._font_title = pygame.font.Font(None, 90)  # Titre gros
        self._font_btn = pygame.font.Font(None, 42)  # Boutons moyens
        self._bg_image = load_background(self.director.screen)

        # 3 boutons: LOCAL/NETWORK/VS AI
        self._btn_labels = ["LOCAL", "NETWORK", "VS AI"]
        self._btn_rects = []  # Rectangles collision (recalculés)
        self._btn_offsets = [0.0] * len(self._btn_labels)  # Décalage animation
        self._back_offset = 0.0  # Animation BACK
        self._back_rect = pygame.Rect(0, 0, 0, 0)  # Init vide

    def handle_event(self, event):
        # Clic gauche sur bouton → action selon label
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self._btn_labels, self._btn_rects)):
                if rect.collidepoint(event.pos):
                    # Sauvegarde version choisie (local/network/vsai)
                    self.director.game_config["version"] = label.lower()
                    if self.director.game_config.get("mode") == "classic":
                        from .orientation_menu import orientation_scene
                        self.director.change_scene(orientation_scene)
                    else:
                        from .loading import loading_scene
                        self.director.change_scene(loading_scene)
            # Clic BACK
            if self._back_rect.collidepoint(event.pos):
                from .players_menu import players_scene
                self.director.change_scene(players_scene)

    def update(self):
        pass  # Pas d'animation continue

    def draw(self, screen):
        # Adapte fond + zoom
        if self._bg_image.get_size() != screen.get_size():
            self._bg_image = load_background(screen)
        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self._bg_image, self.director.current_zoom)

        w, h = screen.get_size()

        # Titre à gauche haut
        title_surf = self._font_title.render("VERSION", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        # GEOMETRIE BOUTONS: centrés verticalement, espacés
        btn_w, btn_h = 320, 60
        spacing = 18
        margin_left = 60
        target_offset = 20  # Décalage max au survol
        anim_speed = 0.18  # Fluidité animation
        total_h = len(self._btn_labels) * (btn_h + spacing) - spacing
        start_y = (h - total_h) // 2  # Centré vertical

        self._btn_rects = []  # Reset rectangles collision
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self._btn_labels):
            base_x = margin_left
            y = start_y + i * (btn_h + spacing)

            # Test survol (position animée)
            hovered_rect = pygame.Rect(base_x + self._btn_offsets[i], y, btn_w, btn_h)
            hovered = hovered_rect.collidepoint(mouse_pos)

            # Animation décalage (vient/décale au survol)
            if hovered:
                self._btn_offsets[i] += (target_offset - self._btn_offsets[i]) * anim_speed
            else:
                self._btn_offsets[i] += (0 - self._btn_offsets[i]) * anim_speed

            # Position finale + collision (base fixe)
            x = base_x + self._btn_offsets[i]
            rect = pygame.Rect(x, y, btn_w, btn_h)
            self._btn_rects.append(pygame.Rect(base_x, y, btn_w, btn_h))  # Collision fixe

            # Texte bouton (gauche +20px)
            text_surf = self._font_btn.render(label, True, (240, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            # Bordure blanche au survol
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
