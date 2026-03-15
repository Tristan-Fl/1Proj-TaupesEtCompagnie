import pygame
from ui.utils import load_background, draw_background_zoomed
from ui.variable_ui import UIConfig


class MainMenuScene:
    def __init__(self, director):
        self.__director = director
        self.__font_title = pygame.font.Font(None, 90)  # Titre
        self.__font_btn = pygame.font.Font(None, 42)  # Boutons
        self.__bg_image = load_background(self.__director.get_screen())

        self.__ui_config = UIConfig()

        # Zoom pour scenes serré
        self.__ZOOM_TARGET = self.__ui_config.menu_zoom

        self.__exit_offset = 0.0
        self.__exit_rect = pygame.Rect(0, 0, 0, 0)

        # 5 boutons scenes principal
        self.__btn_texts = ["PLAY", "THEMES", "SETTINGS", "CREDITS"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_texts)  # Animation décalage

    def get_zoom_target(self):
        return self.__ZOOM_TARGET

    def handle_event(self, event):
        # Clic sur bouton par index (0=PLAY, 4=EXIT)
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(mouse_pos):
                    #Play
                    if i == 0:
                        self.__director.change_scene("mode")
                    #Thems
                    elif i == 1:
                        print("themes")
                    #Settings
                    elif i == 2:
                        self.__director.change_scene("settings")
                    #Credits
                    elif i == 3:
                        print("credits")
                #Exit
                if hasattr(self, "_exit_rect") and self.__exit_rect.collidepoint(mouse_pos):
                    self.__director.running = False

    def update(self):
        pass

    def draw(self, screen):
        # Fond + zoom
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)
        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        w, h = screen.get_size()

        # Titre
        title_surf = self.__font_title.render("MENU", True, (240, 255, 255))
        screen.blit(title_surf, (60, int(h * 0.08)))

        start_y = int(h * self.__ui_config.spaceTilte)

        self.__btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        for i, label in enumerate(self.__btn_texts):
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
            self.__btn_rects.append(pygame.Rect(base_x, y, self.__ui_config.btn_w, self.__ui_config.btn_h))

            # Texte bouton
            text_surf = self.__font_btn.render(label, True, (240, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            if hovered:
                pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)

        # Exit
        exit_y = h - self.__ui_config.btn_h - 30
        hovered_exit = pygame.Rect(self.__ui_config.margin_left + self.__exit_offset, exit_y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse_pos)

        if hovered_exit:
            self.__exit_offset += (self.__ui_config.target_offset - self.__exit_offset) * self.__ui_config.anim_speed
        else:
            self.__exit_offset += (0 - self.__exit_offset) * self.__ui_config.anim_speed

        exit_x = self.__ui_config.margin_left + self.__exit_offset
        self.__exit_rect = pygame.Rect(self.__ui_config.margin_left, exit_y, self.__ui_config.btn_w, self.__ui_config.btn_h)

        exit_surf = self.__font_btn.render("EXIT", True, (240, 255, 255))
        screen.blit(exit_surf, exit_surf.get_rect(midleft=(exit_x + 20, exit_y + self.__ui_config.btn_h // 2)))

        if hovered_exit:
            pygame.draw.rect(screen, (255, 255, 255),
                             pygame.Rect(exit_x, exit_y, self.__ui_config.btn_w, self.__ui_config.btn_h),
                             2, border_radius=10)
