import pygame
from ui.scenes.base_scene import BaseScene


class CreditsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self.__scroll_y   = 0
        self.__content  = self.__build_content()
        self.__max_scroll = 0

    def __build_content(self):
        cfg = self._ui_config

        WHITE  = self._director.ui_config.white_color_100
        GREY   = (160, 160, 190)
        ACCENT = (100, 180, 255)
        GOLD   = (220, 190, 60)
        DIM    = (100, 100, 130)

        # (font, texte, couleur, margin_top, margin_left)
        return [
            (cfg.font_btn,   "Original Game", GOLD,   0, 0),
            (cfg.font_phase, "Taupes and Company", WHITE,  8, 0),
            (cfg.font_ui,    "© Virginia Charves & Bertram Kaes", GREY, 4, 0),
            (cfg.font_ui,    "Edited by Ravensburger", GREY, 4, 0),

            (cfg.font_btn,   "Customer", ACCENT, 36, 0),
            (cfg.font_phase, "Smart Kids", WHITE, 8, 0),
            (cfg.font_ui,    "Adaptation of the set to digital", GREY, 4, 15),

            (cfg.font_btn,   "Team", ACCENT, 36, 0),
            (cfg.font_phase, "Project leader", WHITE,  8, 0),
            (cfg.font_ui,    "Timoté BOURLON", GREY, 4, 15),
            (cfg.font_phase, "Game logic", WHITE, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", GREY, 4, 15),
            (cfg.font_ui,    "Timoté BOURLON", GREY, 4, 15),
            (cfg.font_phase, "Graphic director", WHITE, 8, 0),
            (cfg.font_ui,    "Tristan FLOGNY", GREY,  4, 15),
            (cfg.font_phase, "Song designer", WHITE, 8, 0),
            (cfg.font_ui,     "Maxence GATIGNOL", GREY, 4, 15),
            (cfg.font_phase, "Graphique designer", WHITE, 8, 0),
            (cfg.font_ui,    "Maxence GATIGNOL", GREY, 4, 15),
            (cfg.font_ui, "Tristan FLOGNY", GREY, 4, 15),
            (cfg.font_phase, "Network", WHITE, 8, 0),
            (cfg.font_ui,    "Timoté BOURLON", GREY,  4, 15),
            (cfg.font_phase, "Artificial intelligence", WHITE, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", GREY, 4, 15),
            (cfg.font_phase, "Translation and Logic Translation", WHITE, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", GREY, 4, 15),

            (cfg.font_btn,   "Technical stack", ACCENT, 36, 0),
            (cfg.font_phase, "Language & engine", WHITE, 8, 0),
            (cfg.font_ui,    "Python 3  +  Pygame", GREY, 4, 15),
            (cfg.font_phase, "Hexagonal grids", WHITE, 16, 0),
            (cfg.font_ui,    "Home-made algorithm (Without library)", GREY, 4, 15),
            (cfg.font_phase, "Network", WHITE, 16, 0),
            (cfg.font_ui,    "Sockets TCP (Python standard library)", GREY, 4, 15),
            (cfg.font_phase, "Versioning", WHITE, 16, 0),
            (cfg.font_ui,    "GitHub", GREY, 4, 15),
            (cfg.font_ui, "Documentation", WHITE, 4, 0),
            (cfg.font_ui, "Sphinx", GREY, 4, 15),

            (cfg.font_btn,   "Graphical themes", ACCENT, 36, 0),
            (cfg.font_ui,    "DEFAULT", WHITE, 8, 0),
            (cfg.font_ui, "Classic Taupes", GREY, 8, 15),
            (cfg.font_ui,    "AGENTS", WHITE, 4, 0),
            (cfg.font_ui, "Espions", GREY, 4, 15),

            (cfg.font_btn,   "Award", GOLD, 36, 0),
            (cfg.font_ui,    "SUPINFO Promo 2025 (Group 1 Tours)", WHITE, 8, 0),
            (cfg.font_ui,    "BoardGameGeek (Visual assets)", GREY, 4, 0),
            (cfg.font_ui,    "Ravensburger (Official rules)", GREY, 4, 0),
            (cfg.font_ui,    "Pygame Community", GREY, 4, 0),
            (cfg.font_ui,    "Sound effects obtained on https://www.zapsplat.com", GREY, 4, 0),
            (cfg.font_ui,    "& all beta testers", DIM, 4, 0),

            (cfg.font_ui, "This 6-month school project was carried out as part", GREY, 36, 0),
            (cfg.font_ui, "of a level progression assessment during the", GREY, 4, 0),
            (cfg.font_ui, "2025 - 2026 academic year. All intellectual rights", GREY, 4, 0),
            (cfg.font_ui, "of this work belong to its authors. It may not", GREY, 4, 0),
            (cfg.font_ui, "under any circumstances be copied, reproduced,", GREY, 4, 0),
            (cfg.font_ui, "or reused.", GREY, 4, 0),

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
        self._utils.display_title(screen, "CREDITS")

        cfg       = self._ui_config
        w, h      = screen.get_size()
        cx        = w // 15
        top       = int(h * cfg.spaceTilte) + cfg.header_h - 70
        bottom    = h - cfg.footer_h - 48
        clip_rect = pygame.Rect(0, top, w, bottom - top)

        screen.set_clip(clip_rect)

        y = top + 24 - self.__scroll_y
        for font, text, color, mt, ml in self.__content:
            y += mt
            surf = font.render(text, True, color)
            screen.blit(surf, surf.get_rect(topleft=(cx + ml, y)))
            y += surf.get_height() + 4

        # Hauteur totale scrollable
        content_bottom = y + self.__scroll_y
        self.__max_scroll = max(0, content_bottom - bottom)

        screen.set_clip(None)

        # Indicateur de scroll si contenu tronqué
        if self.__max_scroll > 0:
            pct  = self.__scroll_y / self.__max_scroll
            bh   = max(40, int((bottom - top) * (bottom - top) / (content_bottom - top)))
            by   = top + int(pct * (bottom - top - bh))
            pygame.draw.rect(screen, (60, 60, 90),  pygame.Rect(w - 10, top,  6, bottom - top),  border_radius=3)
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(w - 10, by, 6, bh),             border_radius=3)

        self.draw_back_btn(screen)