import pygame
from ui.scenes.base_scene import BaseScene


class GuideScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self.__scroll_y   = 0
        self.__content  = self.build_content()
        self.__max_scroll = 0

    def build_content(self):
        cfg = self._ui_config

        WHITE = cfg.white_color_100
        GREY = cfg.text_secondary
        ACCENT = cfg.color_accent
        GOLD = cfg.color_gold

        return [
            (cfg.font_btn, "GOAL", GOLD, 0, 0),
            (cfg.font_ui, "Move one of your pieces to the central hole", WHITE, 12, 15),
            (cfg.font_ui, "of the bottom board to win the Golden Shovel.", WHITE, 4, 15),

            (cfg.font_btn, "SETUP (CLASSIC MODE)", ACCENT, 36, 0),
            (cfg.font_phase, "Players", WHITE, 12, 0),
            (cfg.font_ui, "2 to 4 players.", GREY, 4, 15),

            (cfg.font_phase, "Pieces per player", WHITE, 16, 0),
            (cfg.font_ui, "2 players: 10 pieces", GREY, 4, 15),
            (cfg.font_ui, "3 players: 7 pieces", GREY, 4, 15),
            (cfg.font_ui, "4 players: 6 pieces", GREY, 4, 15),

            (cfg.font_phase, "Discs", WHITE, 16, 0),
            (cfg.font_ui, "Each player has 6 numbered discs:", GREY, 4, 15),
            (cfg.font_ui, "1, 2, 2, 3, 3, 4", GREY, 4, 30),

            (cfg.font_phase, "Boards", WHITE, 16, 0),
            (cfg.font_ui, "Stack the boards from bottom to top:", GREY, 4, 15),
            (cfg.font_ui, "blue, orange, red, green.", GREY, 4, 30),

            (cfg.font_phase, "Placement", WHITE, 16, 0),
            (cfg.font_ui, "Place all pieces one by one on empty", GREY, 4, 15),
            (cfg.font_ui,"spaces of the top board.", GREY, 4, 15),

            # TURN
            (cfg.font_btn, "PLAYER TURN", ACCENT, 36, 0),

            (cfg.font_phase, "1. Draw a disc", WHITE, 12, 0),
            (cfg.font_ui, "Flip one of your face-down discs at random.", GREY, 4, 15),

            (cfg.font_phase, "2. Move a piece", WHITE, 16, 0),
            (cfg.font_ui, "Choose one of your pieces and move it", GREY, 4, 15),
            (cfg.font_ui, "exactly the number of spaces shown", GREY, 4, 15),
            (cfg.font_ui, "in a straight line.", GREY, 4, 15),

            # RULES
            (cfg.font_btn, "MOVEMENT RULES", ACCENT, 36, 0),

            (cfg.font_ui, "• You may not end your move on an occupied space.", WHITE, 8, 15),

            (cfg.font_ui, "• You may not jump over another piece.", WHITE, 8, 15),

            (cfg.font_ui, "• If at least one piece can move,", WHITE, 8, 15),
            (cfg.font_ui, "you must move one.", WHITE, 4, 30),
            (cfg.font_ui,"• If all your pieces are in holes,", WHITE, 8, 15),
            (cfg.font_ui,"you may pass.", WHITE, 4, 30),

            # BOARDS
            (cfg.font_btn, "BOARDS AND WINNING", ACCENT, 36, 0),

            (cfg.font_ui, "When all holes of a board are filled,", GREY, 8, 15),
            (cfg.font_ui, "lift that board:", GREY, 4, 15),
            (cfg.font_ui, "only pieces in holes continue", GREY, 4, 30),
            (cfg.font_ui, "on the next board.", GREY, 4, 30),
            (cfg.font_ui, "Players with no pieces are eliminated.", GREY, 12, 15),
            (cfg.font_ui, "The first piece reaching the central hole", GREY, 12, 15),
            (cfg.font_ui, "of the bottom board wins.", GREY, 4, 15),

            # SPECIAL
            (cfg.font_btn, "SPECIAL SPACES", GOLD, 36, 0),
            (cfg.font_ui, "If a piece ends its move on a special space,", WHITE, 8, 15),
            (cfg.font_ui, "the player gets an extra move", WHITE, 4, 15),
            (cfg.font_ui, "(same piece or another).", WHITE, 4, 30),
            (cfg.font_ui, "However, the piece may not end again", WHITE, 12, 15),
            (cfg.font_ui, "on another special space.", WHITE, 4, 15),
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 4:
                self.__scroll_y = max(0, self.__scroll_y - 24)
            elif event.button == 5:
                self.__scroll_y = min(self.__max_scroll, self.__scroll_y + 24)
            elif self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self._director.audio.play_sfx("click")
                self.__scroll_y = max(0, self.__scroll_y - 24)
            elif event.key == pygame.K_DOWN:
                self._director.audio.play_sfx("click")
                self.__scroll_y = min(self.__max_scroll, self.__scroll_y + 24)
            elif event.key == pygame.K_ESCAPE:
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, "GUIDE")

        cfg = self._ui_config
        w, h = screen.get_size()
        cx = w // 15
        top = int(h * cfg.spaceTilte) + cfg.header_h - 70
        bottom = h - cfg.footer_h - 48
        clip_rect = pygame.Rect(0, top, w, bottom - top)

        screen.set_clip(clip_rect)

        y = top + 24 - self.__scroll_y
        for font, text, color, mt, ml in self.__content:
            y += mt

            shadow = font.render(text, True, (0, 0, 0))
            screen.blit(shadow, (cx + ml + 2, y + 2))

            surf = font.render(text, True, color)
            screen.blit(surf, (cx + ml, y))

            y += surf.get_height() + 4

        # Hauteur totale scrollable
        content_bottom = y + self.__scroll_y
        self.__max_scroll = max(0, content_bottom - bottom)


        screen.set_clip(None)

        # Indicateur de scroll si contenu tronqué
        if self.__max_scroll > 0:
            pct = self.__scroll_y / self.__max_scroll
            bh = max(40, int((bottom - top) * (bottom - top) / (content_bottom - top)))
            by = top + int(pct * (bottom - top - bh))
            pygame.draw.rect(screen, (60, 60, 90),  pygame.Rect(w - 10, top,  6, bottom - top), border_radius=3)
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(w - 10, by, 6, bh), border_radius=3)

        self.draw_back_btn(screen)