import pygame
from .utils import load_background


class versions_scene:
    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 80)
        self.font_btn = pygame.font.Font(None, 36)

        self.bg_image = load_background(self.director.screen)

        self.version_buttons = [
            ("LOCAL", pygame.Rect(420, 260, 360, 70)),
            ("NETWORK", pygame.Rect(420, 350, 360, 70)),
            ("VS AI", pygame.Rect(420, 440, 360, 70)),
        ]

        self.back_rect = pygame.Rect(420, 600, 360, 70)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            for label, rect in self.version_buttons:
                if rect.collidepoint((mx, my)):
                    self.director.game_config["version"] = label.lower()
                    if self.director.game_config.get("mode") == "classic":
                        from .orientation_menu import orientation_scene
                        self.director.change_scene(orientation_scene)

                    return

            if self.back_rect.collidepoint((mx, my)):
                from .players_menu import players_scene
                self.director.change_scene(players_scene)

    def update(self):
        pass

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = pygame.image.load("ui/assets/bg/spy_bg.png")
            self.bg_image = pygame.transform.scale(self.bg_image, screen.get_size())

        screen.blit(self.bg_image, (0, 0))

        title = self.font_title.render("VERSION", True, (240, 255, 255))
        screen.blit(title, title.get_rect(center=(600, 160)))

        mouse_pos = pygame.mouse.get_pos()

        for label, rect in self.version_buttons:
            color = (200, 255, 200) if rect.collidepoint(mouse_pos) else (131, 238, 255)
            pygame.draw.rect(screen, color, rect, border_radius=15)
            pygame.draw.rect(screen, (0, 255, 255), rect, 3, border_radius=15)

            txt = self.font_btn.render(label, True, (0, 0, 0))
            screen.blit(txt, txt.get_rect(center=rect.center))

        color = (180, 120, 255) if self.back_rect.collidepoint(mouse_pos) else (120, 80, 200)
        pygame.draw.rect(screen, color, self.back_rect, border_radius=15)
        pygame.draw.rect(screen, (180, 140, 255), self.back_rect, 4, border_radius=15)

        back_txt = self.font_btn.render("BACK", True, (255, 255, 255))
        screen.blit(back_txt, back_txt.get_rect(center=self.back_rect.center))
