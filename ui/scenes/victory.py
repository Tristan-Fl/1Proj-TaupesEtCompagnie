import pygame
from ui.utils import load_background, draw_background_zoomed
from ui.variable_ui import *
import math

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

        self.__final_tiles = self.__director.game_config.get("final_tiles")
        self.__final_rotations = self.__director.game_config.get("final_rotations")
        self.__final_board = self.__director.game_config.get("final_board")

        self.__hex_size = 35
        self.__offset_x = 0
        self.__offset_y = 0

    def get_zoom_target(self):
        return self.__ZOOM_TARGET

    # Gere les clics
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.__menu_rect.collidepoint(event.pos):
                self.__director.change_scene("main")
            if self.__play_rect.collidepoint(event.pos):
                self.__director.change_scene("main")

    def update(self):
        pass

    def rotate_coords(self, q, r, steps):
        for _ in range(steps % 6):
            q, r = -r, q + r
        return q, r

    def hex_to_pixel(self, q, r):
        steps = self.__final_rotations[self.__final_board]
        q, r = self.rotate_coords(q, r, steps)
        x = self.__hex_size * (math.sqrt(3) * q + math.sqrt(3) / 2 * r) + self.__offset_x
        y = self.__hex_size * (3 / 2 * r) + self.__offset_y
        return x, y

    def draw_hexagon(self, surface, color, center, opacity=120, border_color=None, border_width=2):
        size = self.__hex_size
        temp = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
        points = []
        for i in range(6):
            angle_rad = math.pi/180*(60*i - 30)
            points.append((size + size*math.cos(angle_rad), size + size*math.sin(angle_rad)))
        pygame.draw.polygon(temp, (*color, opacity), points)
        bc = (*border_color, 255) if border_color else (255, 255, 255, 50)
        if border_width > 0:
            pygame.draw.polygon(temp, bc, points, border_width)
        surface.blit(temp, (center[0]-size, center[1]-size))

    def compute_board_layout(self, board_rect):
        cx = board_rect.centerx
        cy = board_rect.centery

        raw = []
        for t in self.__final_tiles:
            q, r, _ = t.get_qrs()
            raw.append((math.sqrt(3) * q + math.sqrt(3) / 2 * r, 3 / 2 * r))

        raw_grid_w = (max(p[0] for p in raw) - min(p[0] for p in raw)) + math.sqrt(3) * 2
        raw_grid_h = (max(p[1] for p in raw) - min(p[1] for p in raw)) + 3

        fit = 0.82
        size = int(min((board_rect.w * fit) / raw_grid_w, (board_rect.h * fit) / raw_grid_h))
        self.__hex_size = max(size, 1)

        positions_raw = []
        for t in self.__final_tiles:
            q, r, _ = t.get_qrs()
            positions_raw.append(
                (self.__hex_size * (math.sqrt(3) * q + math.sqrt(3) / 2 * r), self.__hex_size * (3 / 2 * r)))

        hex_half_w = (math.sqrt(3) / 2) * self.__hex_size
        hex_half_h = self.__hex_size

        bbox_cx = (min(p[0] for p in positions_raw) - hex_half_w + max(p[0] for p in positions_raw) + hex_half_w) / 2
        bbox_cy = (min(p[1] for p in positions_raw) - hex_half_h + max(p[1] for p in positions_raw) + hex_half_h) / 2
        self.__offset_x = cx - bbox_cx
        self.__offset_y = cy - bbox_cy

    def draw_final_board(self, screen, board_rect):
        if not self.__final_tiles:
            return

        self.compute_board_layout(board_rect)

        pygame.draw.rect(screen, (20, 20, 35), board_rect, border_radius=12)
        pygame.draw.rect(screen, (60, 60, 90), board_rect, 2, border_radius=12)

        screen.set_clip(board_rect)

        player_colors = self.__ui_config.player_colors

        for tile in self.__final_tiles:
            q, r, _ = tile.get_qrs()
            pos = self.hex_to_pixel(q, r)

            pawn = tile.get_pawn()
            if pawn is not None:
                color = player_colors[pawn.get_player()%len(player_colors)]
                border = color
            else:
                color = (45, 45, 65)
                border = (80, 80, 110)

            self.draw_hexagon(screen, color, pos, opacity=180, border_color=border, border_width=2)

        screen.set_clip(None)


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

        board_rect = pygame.Rect(w//2, int(h*0.08),w//2-20, h-int(h*0.08)-20)
        self.draw_final_board(screen, board_rect)
