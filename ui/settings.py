import pygame
from .utils import load_background


class settings_scene:
    ZOOM_TARGET = 1.35  # Zoom modéré

    def __init__(self, director):
        self.director = director
        self._font_title = pygame.font.Font(None, 90)  # Titre
        self._font_btn = pygame.font.Font(None, 42)  # Boutons
        self._font = pygame.font.Font(None, 32)  # Options texte
        self._bg_image = load_background(self.director.screen)

        self._is_fullscreen = getattr(self.director, 'fullscreen', False)  # État plein écran

        self._btn_labels = ["FULLSCREEN"]  # BACK retiré
        self._btn_rects = []
        self._btn_offsets = [0.0] * len(self._btn_labels)  # Animation décalage
        self._back_offset = 0.0  # Animation BACK
        self._back_rect = pygame.Rect(0, 0, 0, 0)  # Init vide

    # Bascule plein écran + redimensionne écran
    def toggle_fullscreen(self):
        self._is_fullscreen = not self._is_fullscreen
        self.director.fullscreen = self._is_fullscreen
        if self._is_fullscreen:
            self.director.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.director.screen = pygame.display.set_mode((1200, 700))  # Résolution fixe
        self._bg_image = load_background(self.director.screen)  # Rafraîchit fond

    def handle_event(self, event):
        # Clic sur bouton → toggle ou back
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self._btn_labels, self._btn_rects):
                if rect.collidepoint(event.pos):
                    if label == "FULLSCREEN":
                        self.toggle_fullscreen()
            # Clic BACK
            if self._back_rect.collidepoint(event.pos):
                from .menu import main_menu_scene
                self.director.change_scene(main_menu_scene)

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
        title_surf = self._font_title.render("SETTINGS", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        # Options statiques (langue/volume - placeholders)
        opt_texts = ["Language : Français", "Volume : 75%"]
        for i, text in enumerate(opt_texts):
            txt_surf = self._font.render(text, True, (200, 220, 255))
            screen.blit(txt_surf, (60, int(h * 0.35) + i * 50))

        # GEOMETRIE BOUTONS: bas écran
        btn_w, btn_h = 320, 60
        spacing = 18
        margin_left = 60
        target_offset = 20
        anim_speed = 0.18
        total_h = len(self._btn_labels) * (btn_h + spacing) - spacing
        start_y = int(h * 0.55)  # Début bas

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

            # Label dynamique FULLSCREEN (ON/OFF + couleur)
            if label == "FULLSCREEN":
                fs_state = "ON" if self._is_fullscreen else "OFF"
                display_label = f"FULLSCREEN : {fs_state}"
                color = (100, 255, 100) if self._is_fullscreen else (255, 100, 100)
            else:
                display_label = label
                color = (240, 255, 255)

            text_surf = self._font_btn.render(display_label, True, color)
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
