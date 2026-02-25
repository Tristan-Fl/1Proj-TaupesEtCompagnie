import pygame
from .utils import load_background


class main_menu_scene:
    ZOOM_TARGET = 1.15  # Zoom large (menu principal)

    def __init__(self, director):
        self.director = director
        self._font_title = pygame.font.Font(None, 90)  # Titre
        self._font_btn = pygame.font.Font(None, 42)  # Boutons
        self._bg_image = load_background(self.director.screen)

        # 5 boutons menu principal
        self._btn_texts = ["PLAY", "THEMES", "SETTINGS", "CREDITS", "EXIT"]
        self._btn_rects = []
        self._btn_offsets = [0.0] * len(self._btn_texts)  # Animation décalage

    def handle_event(self, event):
        # Clic sur bouton par index (0=PLAY, 4=EXIT)
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self._btn_rects):
                if rect.collidepoint(mouse_pos):
                    if i == 0:  # PLAY → mode_menu
                        from .mode_menu import mode_menu_scene
                        self.director.change_scene(mode_menu_scene)
                    elif i == 1:  # THEMES → placeholder
                        print("themes")
                    elif i == 2:  # SETTINGS → menu paramètres
                        from .settings import settings_scene
                        self.director.change_scene(settings_scene)
                    elif i == 3:  # CREDITS → placeholder
                        print("credits")
                    elif i == 4:  # EXIT → ferme jeu
                        self.director.running = False

    def update(self):
        pass

    def draw(self, screen):
        # Fond + zoom
        if self._bg_image.get_size() != screen.get_size():
            self._bg_image = load_background(screen)
        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self._bg_image, self.director.current_zoom)

        w, h = screen.get_size()

        # Titre
        title_surf = self._font_title.render("MENU", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        # BOUTONS CENTRÉS: système standard
        btn_w, btn_h = 320, 60
        spacing = 18
        margin_left = 60
        target_offset = 20
        anim_speed = 0.18
        total_h = len(self._btn_texts) * (btn_h + spacing) - spacing
        start_y = (h - total_h) // 2

        self._btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self._btn_texts):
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
