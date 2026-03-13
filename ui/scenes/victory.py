import pygame
from ui.utils import load_background, draw_background_zoomed
from ui.variable_ui import *

class VictoryScene:
    # Initialise la scenes
    def __init__(self, director):
        self.__director = director
        self.__font_title = pygame.font.Font(None, 90)
        self.__font_sub = pygame.font.Font(None, 52)
        self.__font_btn = pygame.font.Font(None, 42)
        self.__bg_image = load_background(self.__director.get_screen())

        self.__ui_config = UIConfig()

        # Zoom pour scenes serré
        self.__ZOOM_TARGET = self.__ui_config.victory_zoom

        self.__menu_offset = 0.0
        self.__play_offset = 0.0
        self.__menu_rect = pygame.Rect(0, 0, 0, 0)
        self.__play_rect = pygame.Rect(0, 0, 0, 0)

        self.__player_colors = [(220,70,70),(70,120,220),(70,200,70),(220,190,60)]
        self.__winner = self.__director.game_config.get("winner", None)
        self.__winner_id = self.__winner.get_id() if self.__winner else 0
        self.__winner_name = f"PLAYER {self.__winner_id + 1}"
        self.__winner_color = self.__player_colors[self.__winner_id % len(self.__player_colors)]

    # Gere les clics
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.__menu_rect.collidepoint(event.pos):
                self.__director.change_scene("main")
            if self.__play_rect.collidepoint(event.pos):
                self.__director.change_scene("main")

    def update(self):
        pass

    # Dessine la scenes
    def draw(self, screen):
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)
        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        w, h = screen.get_size()
        mouse = pygame.mouse.get_pos()

        # Titre VICTORY
        title_surf = self.__font_title.render("VICTORY", True, self.__winner_color)
        screen.blit(title_surf, (self.__ui_config.margin_left, int(h*0.08)))

        # Nom du gagnant
        sub_surf = self.__font_sub.render(f"{self.__winner_name} WINS!", True, (240, 255, 255))
        screen.blit(sub_surf, (self.__ui_config.margin_left, int(h*0.08)+95))

        # Ligne decorative
        pygame.draw.rect(screen, self.__winner_color,pygame.Rect(self.__ui_config.margin_left, int(h*0.08)+155, 200, 4), border_radius=2)

        # Bouton PLAY AGAIN
        play_y = h-self.__ui_config.btn_h*2-self.__ui_config.spacing-30
        self.__play_rect = pygame.Rect(self.__ui_config.margin_left, play_y, self.__ui_config.btn_w, self.__ui_config.btn_h)
        play_hov = pygame.Rect(self.__ui_config.margin_left+self.__play_offset, play_y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse)
        if play_hov:
            self.__play_offset += (self.__ui_config.target_offset-self.__play_offset)*self.__ui_config.anim_speed
        else:
            self.__play_offset += (0-self.__play_offset)*self.__ui_config.anim_speed
        play_x = self.__ui_config.margin_left + self.__play_offset
        play_surf = self.__font_btn.render("PLAY AGAIN", True, (240, 255, 255))
        screen.blit(play_surf, play_surf.get_rect(midleft=(play_x + 20, play_y + self.__ui_config.btn_h // 2)))
        if play_hov:
            pygame.draw.rect(screen, (255, 255, 255),pygame.Rect(play_x, play_y, self.__ui_config.btn_w, self.__ui_config.btn_h), 2, border_radius=10)

        # Bouton MAIN MENU
        menu_y = h-self.__ui_config.btn_h-30
        self.__menu_rect = pygame.Rect(self.__ui_config.margin_left, menu_y, self.__ui_config.btn_w, self.__ui_config.btn_h)
        menu_hov = pygame.Rect(self.__ui_config.margin_left+self.__menu_offset, menu_y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse)
        if menu_hov:
            self.__menu_offset += (self.__ui_config.target_offset - self.__menu_offset)*self.__ui_config.anim_speed
        else:
            self.__menu_offset += (0-self.__menu_offset)*self.__ui_config.anim_speed
        menu_x = self.__ui_config.margin_left + self.__menu_offset
        menu_surf = self.__font_btn.render("MAIN MENU", True, (240, 255, 255))
        screen.blit(menu_surf, menu_surf.get_rect(midleft=(menu_x+20, menu_y+self.__ui_config.btn_h//2)))
        if menu_hov:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(menu_x, menu_y, self.__ui_config.btn_w, self.__ui_config.btn_h), 2, border_radius=10)
