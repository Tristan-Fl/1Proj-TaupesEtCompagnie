import pygame
from .utils import load_background


class players_scene:
    ZOOM_TARGET = 1.85  # Zoom serré pour boutons

    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 90)  # Titre
        self.font_btn = pygame.font.Font(None, 42)  # Boutons
        self.bg_image = load_background(self.director.screen)

        self.player_choices = [2, 3, 4]  # Options joueurs
        # Boutons: "2 PLAYERS", "3 PLAYERS", "4 PLAYERS", "BACK"
        self.btn_labels = [f"{n} PLAYERS" for n in self.player_choices] + ["BACK"]
        self.btn_rects = []
        self.btn_offsets = [0.0] * len(self.btn_labels)  # Animation

    def handle_event(self, event):
        # Clic → choix joueurs ou back
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.btn_labels, self.btn_rects)):
                if rect.collidepoint(event.pos):
                    if label == "BACK":
                        # Navigation inverse selon mode
                        if self.director.game_config.get("mode") == "classic":
                            from .mode_menu import mode_menu_scene
                            self.director.change_scene(mode_menu_scene)
                        else:
                            from .custom_menu import custom_boards_scene
                            self.director.change_scene(custom_boards_scene)
                    else:
                        # Sauvegarde nb joueurs → menu versions
                        n = self.player_choices[i]
                        self.director.game_config["players"] = n
                        from .version_menu import versions_scene
                        self.director.change_scene(versions_scene)

    def update(self):
        pass

    def draw(self, screen):
        # Fond adaptatif + zoom
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = load_background(screen)
        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self.bg_image, self.director.current_zoom)

        w, h = screen.get_size()

        # Titre gauche haut
        title_surf = self.font_title.render("PLAYERS", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        # GEOMETRIE BOUTONS: centrés verticalement
        btn_w, btn_h = 320, 60
        spacing = 18
        margin_left = 60
        target_offset = 20
        anim_speed = 0.18
        total_h = len(self.btn_labels) * (btn_h + spacing) - spacing
        start_y = (h - total_h) // 2

        self.btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self.btn_labels):
            base_x = margin_left
            y = start_y + i * (btn_h + spacing)

            # Survol + animation décalage
            hovered = pygame.Rect(base_x + self.btn_offsets[i], y, btn_w, btn_h).collidepoint(mouse_pos)
            if hovered:
                self.btn_offsets[i] += (target_offset - self.btn_offsets[i]) * anim_speed
            else:
                self.btn_offsets[i] += (0 - self.btn_offsets[i]) * anim_speed

            x = base_x + self.btn_offsets[i]
            rect = pygame.Rect(x, y, btn_w, btn_h)
            self.btn_rects.append(pygame.Rect(base_x, y, btn_w, btn_h))  # Collision fixe

            # Texte bouton
            text_surf = self.font_btn.render(label, True, (240, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            if hovered:
                pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)
