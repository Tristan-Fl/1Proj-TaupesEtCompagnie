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

        white = cfg.white_color_100
        grey = cfg.text_secondary
        accent = cfg.color_accent
        gold = cfg.color_gold
        dim = cfg.text_dim

        # (font, texte, couleur, margin_top, margin_left)
        return [
            (cfg.font_btn, "Original Game", gold,   0, 0),
            (cfg.font_phase, "Taupes and Company", white,  8, 0),
            (cfg.font_ui, "© Virginia Charves & Bertram Kaes", grey, 4, 0),
            (cfg.font_ui, "Edited by Ravensburger", grey, 4, 0),

            (cfg.font_btn, "Customer", accent, 36, 0),
            (cfg.font_phase, "Smart Kids", white, 8, 0),
            (cfg.font_ui, "Adaptation of the set to digital", grey, 4, 15),

            (cfg.font_btn, "Team", accent, 36, 0),
            (cfg.font_phase, "Project leader", white,  8, 0),
            (cfg.font_ui, "Timoté BOURLON", grey, 4, 15),
            (cfg.font_phase, "Game logic", white, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", grey, 4, 15),
            (cfg.font_ui, "Timoté BOURLON", grey, 4, 15),
            (cfg.font_phase, "Graphic director", white, 8, 0),
            (cfg.font_ui, "Tristan FLOGNY", grey,  4, 15),
            (cfg.font_phase, "Song designer", white, 8, 0),
            (cfg.font_ui, "Maxence GATIGNOL", grey, 4, 15),
            (cfg.font_phase, "Graphique designer", white, 8, 0),
            (cfg.font_ui, "Maxence GATIGNOL", grey, 4, 15),
            (cfg.font_ui, "Tristan FLOGNY", grey, 4, 15),
            (cfg.font_phase, "Network", white, 8, 0),
            (cfg.font_ui, "Timoté BOURLON", grey,  4, 15),
            (cfg.font_phase, "Artificial intelligence", white, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", grey, 4, 15),
            (cfg.font_phase, "Translation and Logic Translation", white, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", grey, 4, 15),

            (cfg.font_btn, "Technical stack", accent, 36, 0),
            (cfg.font_phase, "Language & engine", white, 8, 0),
            (cfg.font_ui, "Python 3  +  Pygame", grey, 4, 15),
            (cfg.font_phase, "Hexagonal grids", white, 16, 0),
            (cfg.font_ui, "Home-made algorithm (Without library)", grey, 4, 15),
            (cfg.font_phase, "Network", white, 16, 0),
            (cfg.font_ui, "Sockets TCP (Python standard library)", grey, 4, 15),
            (cfg.font_phase, "Versioning", white, 16, 0),
            (cfg.font_ui, "GitHub", grey, 4, 15),
            (cfg.font_ui, "Documentation", white, 4, 0),
            (cfg.font_ui, "Sphinx", grey, 4, 15),

            (cfg.font_btn, "Graphical themes", accent, 36, 0),
            (cfg.font_ui, "DEFAULT", white, 8, 0),
            (cfg.font_ui, "Classic Taupes", grey, 8, 15),
            (cfg.font_ui, "AGENTS", white, 4, 0),
            (cfg.font_ui, "Espions", grey, 4, 15),

            (cfg.font_btn, "Award", gold, 36, 0),
            (cfg.font_ui, "SUPINFO Promo 2025 (Group 1 Tours)", white, 8, 0),
            (cfg.font_ui, "BoardGameGeek (Visual assets)", grey, 4, 0),
            (cfg.font_ui, "Ravensburger (Official rules)", grey, 4, 0),
            (cfg.font_ui, "Pygame Community", grey, 4, 0),
            (cfg.font_ui, "Sound effects obtained on https://www.zapsplat.com", grey, 4, 0),
            (cfg.font_ui, "& all beta testers", dim, 4, 0),

            (cfg.font_ui, "This 6-month school project was carried out as part", grey, 36, 0),
            (cfg.font_ui, "of a level progression assessment during the", grey, 4, 0),
            (cfg.font_ui, "2025 - 2026 academic year. All intellectual rights", grey, 4, 0),
            (cfg.font_ui, "of this work belong to its authors. It may not", grey, 4, 0),
            (cfg.font_ui, "under any circumstances be copied, reproduced,", grey, 4, 0),
            (cfg.font_ui, "or reused.", grey, 4, 0),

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
            surf = font.render(text, True, color)
            screen.blit(surf, surf.get_rect(topleft=(cx + ml, y)))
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