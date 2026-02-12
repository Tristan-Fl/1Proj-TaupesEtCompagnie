import pygame
from .utils import load_background

class ModeMenuScene:
    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 80)
        self.font_btn = pygame.font.Font(None, 36)

        self.bg_image = load_background(self.director.screen)



        self.buttons = [
            ("CLASSIC", pygame.Rect(420, 260, 360, 70)),
            ("CUSTOM", pygame.Rect(420, 350, 360, 70)),
            ("BACK", pygame.Rect(420, 480, 360, 70)),
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for label, rect in self.buttons:
                if rect.collidepoint((mx, my)):
                    if label == "CLASSIC":
                        self.director.game_config = {"mode": "classic"}
                        from .players_menu import PlayersScene
                        self.director.change_scene(PlayersScene)
                        # from ui.orientation_menu import OrientationScene
                        # self.director.change_scene(OrientationScene)
                    elif label == "CUSTOM":
                        from .custom_menu import CustomBoardsScene
                        self.director.change_scene(CustomBoardsScene)
                    elif label == "BACK":
                        from .menu import MainMenuScene
                        self.director.change_scene(MainMenuScene)

    def update(self):
        pass

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = pygame.image.load("ui/assets/bg/spy_bg.png")
            self.bg_image = pygame.transform.scale(self.bg_image, screen.get_size())

        screen.blit(self.bg_image, (0, 0))

        title = self.font_title.render("GAMEMODE", True, (240, 255, 255))
        screen.blit(title, title.get_rect(center=(600, 160)))

        mouse_pos = pygame.mouse.get_pos()
        for label, rect in self.buttons:
            color = (200, 255, 200) if rect.collidepoint(mouse_pos) else (131, 238, 255)
            pygame.draw.rect(screen, color, rect, border_radius=15)
            pygame.draw.rect(screen, (0, 255, 255), rect, 3, border_radius=15)

            txt = self.font_btn.render(label, True, (0, 0, 0))
            screen.blit(txt, txt.get_rect(center=rect.center))
