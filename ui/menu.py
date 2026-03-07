import pygame
from .utils import load_background
from .variable_ui import VarUi


class main_menu_scene:
    ZOOM_TARGET = 1.15  # Zoom large (menu principal)

    def __init__(self, director):
        self.director = director
        self._font_title = pygame.font.Font(None, 90)  # Titre
        self._font_btn = pygame.font.Font(None, 42)  # Boutons
        self._bg_image = load_background(self.director.screen)

        self._exit_offset = 0.0
        self._exit_rect = pygame.Rect(0, 0, 0, 0)

        # 5 boutons menu principal
        self._btn_texts = ["PLAY", "THEMES", "SETTINGS", "CREDITS"]
        self._btn_rects = []
        self._btn_offsets = [0.0] * len(self._btn_texts)  # Animation décalage

    def handle_event(self, event):
        # Clic sur bouton par index (0=PLAY, 4=EXIT)
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self._btn_rects):
                if rect.collidepoint(mouse_pos):
                    #Play
                    if i == 0:
                        from .mode_menu import mode_menu_scene
                        self.director.change_scene(mode_menu_scene)
                    #Thems
                    elif i == 1:
                        print("themes")
                    #Settings
                    elif i == 2:
                        from .settings import settings_scene
                        self.director.change_scene(settings_scene)
                    #Credits
                    elif i == 3:
                        print("credits")
                #Exit
                if hasattr(self, "_exit_rect") and self._exit_rect.collidepoint(mouse_pos):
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

        start_y = int(h * VarUi.spaceTilte)

        self._btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self._btn_texts):
            base_x = VarUi.margin_left
            y = start_y + i * (VarUi.btn_h + VarUi.spacing)

            # Survol + animation décalage
            hovered = pygame.Rect(base_x + self._btn_offsets[i], y, VarUi.btn_w, VarUi.btn_h).collidepoint(mouse_pos)
            if hovered:
                self._btn_offsets[i] += (VarUi.target_offset - self._btn_offsets[i]) * VarUi.anim_speed
            else:
                self._btn_offsets[i] += (0 - self._btn_offsets[i]) * VarUi.anim_speed

            x = base_x + self._btn_offsets[i]
            rect = pygame.Rect(x, y, VarUi.btn_w, VarUi.btn_h)
            self._btn_rects.append(pygame.Rect(base_x, y, VarUi.btn_w, VarUi.btn_h))  # Collision fixe

            # Texte bouton
            text_surf = self._font_btn.render(label, True, (240, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            if hovered:
                pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)

        # Exit
        exit_y = h - VarUi.btn_h - 30
        hovered_exit = pygame.Rect(VarUi.margin_left + self._exit_offset, exit_y, VarUi.btn_w, VarUi.btn_h).collidepoint(mouse_pos)

        if hovered_exit:
            self._exit_offset += (VarUi.target_offset - self._exit_offset) * VarUi.anim_speed
        else:
            self._exit_offset += (0 - self._exit_offset) * VarUi.anim_speed

        exit_x = VarUi.margin_left + self._exit_offset
        self._exit_rect = pygame.Rect(VarUi.margin_left, exit_y, VarUi.btn_w, VarUi.btn_h)

        exit_surf = self._font_btn.render("EXIT", True, (240, 255, 255))
        screen.blit(exit_surf, exit_surf.get_rect(midleft=(exit_x + 20, exit_y + VarUi.btn_h // 2)))

        if hovered_exit:
            pygame.draw.rect(screen, (255, 255, 255),
                             pygame.Rect(exit_x, exit_y, VarUi.btn_w, VarUi.btn_h),
                             2, border_radius=10)
