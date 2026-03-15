import random
from ui.utils import *
from ui.variable_ui import *

class OrientationScene:
    # Initialise la scenes
    def __init__(self, director):
        self.director = director
        self.__font_title = pygame.font.Font(None, 90)
        self.__font_btn = pygame.font.Font(None, 42)
        self.__font_val = pygame.font.Font(None, 36)
        self.__font_label = pygame.font.Font(None, 30)
        self.__bg_image = load_background(self.director.get_screen())

        self.__ui_config = UIConfig()

        # Zoom pour scenes serré
        self.__ZOOM_TARGET = self.__ui_config.orientation_zoom

        self.__n_boards = 4
        self.__rotations = [0]*self.__n_boards

        self.__back_offset = 0.0
        self.__random_offset = 0.0
        self.__play_offset = 0.0

        self.__back_rect = pygame.Rect(0, 0, 0, 0)
        self.__random_rect = pygame.Rect(0, 0, 0, 0)
        self.__play_rect = pygame.Rect(0, 0, 0, 0)
        self.__btn_left_rects = []
        self.__btn_right_rects = []

        self.__board_images = self.load_board_images()

    def get_zoom_target(self):
        return self.__ZOOM_TARGET

    # Charge les boards
    def load_board_images(self):
        images = []
        for i in range(1, self.__n_boards+1):
            path = get_path(f"assets/plateau/board{i}.png")
            if os.path.isfile(path):
                images.append(pygame.image.load(path).convert_alpha())
            else:
                images.append(None)
        return images

    # Dessine l'image du plateau pivotee
    def draw_board_preview(self, screen, cx, cy, size, rotation_steps, board_index):
        img = self.__board_images[board_index]
        if img is None:
            return
        angle_deg = rotation_steps*60
        #fix format de l'image
        iw, ih = img.get_size()
        ratio = iw/ih
        if ratio >= 1:
            scaled = pygame.transform.smoothscale(img, (size*2, int(size*2/ratio)))
        else:
            #force l'image en ratio carré
            scaled = pygame.transform.smoothscale(img, (int(size*2*ratio), size*2))
        rotated = pygame.transform.rotate(scaled, -angle_deg)
        rect = rotated.get_rect(center=(int(cx), int(cy)))
        screen.blit(rotated, rect)

    # Gere les clics
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.__back_rect.collidepoint(event.pos):
                self.director.change_scene("version")
                return

            for i, rect in enumerate(self.__btn_left_rects):
                if rect.collidepoint(event.pos):
                    self.__rotations[i] = (self.__rotations[i]-1)%6

            for i, rect in enumerate(self.__btn_right_rects):
                if rect.collidepoint(event.pos):
                    self.__rotations[i] = (self.__rotations[i]+1)%6

            if self.__random_rect.collidepoint(event.pos):
                self.__rotations = [random.randint(0, 5) for _ in range(self.__n_boards)]

            if self.__play_rect.collidepoint(event.pos):
                self.director.game_config["rotations"] = self.__rotations.copy()
                self.director.change_scene("loading")

    def update(self):
        pass

    # Dessine la scenes
    def draw(self, screen):
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)
        draw_background_zoomed(screen, self.__bg_image, self.director.get_zoom())

        w, h = screen.get_size()
        mouse = pygame.mouse.get_pos()

        arrow_w = 44

        # Titre
        title_surf = self.__font_title.render("ORIENTATION", True, (240, 255, 255))
        screen.blit(title_surf, (self.__ui_config.margin_left, int(h*0.08)))

        # Bouton PLAY
        play_y = int(h*self.__ui_config.spaceTilte)
        self.__play_rect = pygame.Rect(self.__ui_config.margin_left, play_y, self.__ui_config.btn_w, self.__ui_config.btn_h)
        play_hov = pygame.Rect(self.__ui_config.margin_left+self.__play_offset, play_y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse)
        if play_hov:
            self.__play_offset += (self.__ui_config.target_offset-self.__play_offset)*self.__ui_config.anim_speed
        else:
            self.__play_offset += (0-self.__play_offset)*self.__ui_config.anim_speed
        play_x = self.__ui_config.margin_left+self.__play_offset
        play_surf = self.__font_btn.render("PLAY", True, (240, 255, 255))
        screen.blit(play_surf, play_surf.get_rect(midleft=(play_x+20, play_y+self.__ui_config.btn_h//2)))
        if play_hov:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(play_x, play_y, self.__ui_config.btn_w, self.__ui_config.btn_h), 2, border_radius=10)

        # Bouton RANDOMIZE
        rand_y = play_y+self.__ui_config.btn_h+self.__ui_config.spacing
        self.__random_rect = pygame.Rect(self.__ui_config.margin_left, rand_y, self.__ui_config.btn_w, self.__ui_config.btn_h)
        rand_hov = pygame.Rect(self.__ui_config.margin_left+self.__random_offset, rand_y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse)
        if rand_hov:
            self.__random_offset += (self.__ui_config.target_offset-self.__random_offset)*self.__ui_config.anim_speed
        else:
            self.__random_offset += (0-self.__random_offset)*self.__ui_config.anim_speed
        rand_x = self.__ui_config.margin_left+self.__random_offset
        rand_surf = self.__font_btn.render("RANDOMIZE", True, (240, 255, 255))
        screen.blit(rand_surf, rand_surf.get_rect(midleft=(rand_x+20, rand_y+self.__ui_config.btn_h//2)))
        if rand_hov:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(rand_x, rand_y, self.__ui_config.btn_w, self.__ui_config.btn_h), 2, border_radius=10)

        # Bouton BACK
        back_y = h-self.__ui_config.btn_h-30
        self.__back_rect = pygame.Rect(self.__ui_config.margin_left, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h)
        back_hov = pygame.Rect(self.__ui_config.margin_left+self.__back_offset, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h).collidepoint(mouse)
        if back_hov:
            self.__back_offset += (self.__ui_config.target_offset-self.__back_offset)*self.__ui_config.anim_speed
        else:
            self.__back_offset += (0-self.__back_offset)*self.__ui_config.anim_speed
        back_x = self.__ui_config.margin_left+self.__back_offset
        back_surf = self.__font_btn.render("BACK", True, (240, 255, 255))
        screen.blit(back_surf, back_surf.get_rect(midleft=(back_x+20, back_y+self.__ui_config.btn_h//2)))
        if back_hov:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(back_x, back_y, self.__ui_config.btn_w, self.__ui_config.btn_h), 2, border_radius=10)

        # 4 boards alignes horizontalement
        boards_top = rand_y+self.__ui_config.btn_h+self.__ui_config.spacing*2
        available_w = w-self.__ui_config.margin_left-20
        cell_w = available_w//self.__n_boards
        available_h = back_y-boards_top-self.__ui_config.spacing
        hex_size = min(cell_w//2-arrow_w-16, available_h//2-40)

        self.__btn_left_rects = []
        self.__btn_right_rects = []

        for i in range(self.__n_boards):
            cx = self.__ui_config.margin_left+i*cell_w+cell_w//2
            cy = boards_top+available_h//2

            # Image plateau pivotee
            self.draw_board_preview(screen, cx, cy-20, hex_size, self.__rotations[i], i)

            # Label boards
            lbl = self.__font_label.render(f"BOARD {i+1}", True, (200, 200, 240))
            screen.blit(lbl, lbl.get_rect(centerx=cx, top=cy+hex_size-10))

            # Valeur degres
            val = self.__font_val.render(f"{self.__rotations[i]*60}°", True, (255, 210, 80))
            screen.blit(val, val.get_rect(centerx=cx, top=cy+hex_size+14))

            # Fleches
            left_rect = pygame.Rect(cx-hex_size-arrow_w, cy-40, arrow_w, 40)
            right_rect = pygame.Rect(cx+hex_size, cy-40, arrow_w, 40)
            self.__btn_left_rects.append(left_rect)
            self.__btn_right_rects.append(right_rect)

            if left_rect.collidepoint(mouse):
                pygame.draw.rect(screen, (255, 255, 255), left_rect, 2, border_radius=6)
            arrow_l = self.__font_btn.render("<", True, (240, 255, 255))
            screen.blit(arrow_l, arrow_l.get_rect(center=left_rect.center))

            if right_rect.collidepoint(mouse):
                pygame.draw.rect(screen, (255, 255, 255), right_rect, 2, border_radius=6)
            arrow_r = self.__font_btn.render(">", True, (240, 255, 255))
            screen.blit(arrow_r, arrow_r.get_rect(center=right_rect.center))