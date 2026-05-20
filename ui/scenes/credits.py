import pygame
from ui.scenes.base_scene import BaseScene


class CreditsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self.__scroll_y   = 0
        self.__content    = self.__build_content()
        self.__max_scroll = 0

    def __build_content(self):
        cfg = self._ui_config

        WHITE  = (240, 255, 255)
        GREY   = (160, 160, 190)
        ACCENT = (100, 180, 255)
        GOLD   = (220, 190, 60)
        DIM    = (100, 100, 130)

        # (font, texte, couleur, margin_top)
        return [
            (cfg.font_btn,   "JEU ORIGINAL",                           GOLD,   0),
            (cfg.font_phase, "Taupes et Compagnie",                    WHITE,  8),
            (cfg.font_ui,    "© Virginia Charves & Bertram Kaes",      GREY,   4),
            (cfg.font_ui,    "Édité par Ravensburger",                  GREY,   4),

            (cfg.font_btn,   "COMMANDITAIRE",                          ACCENT, 36),
            (cfg.font_phase, "Smart Kids",                             WHITE,  8),
            (cfg.font_ui,    "Adaptation du plateau au numérique",     GREY,   4),

            (cfg.font_btn,   "DÉVELOPPEMENT",                          ACCENT, 36),
            (cfg.font_phase, "Chef de projet",                         WHITE,  8),
            (cfg.font_ui,    "   Timoté BOURLON",                         WHITE, 4),
            (cfg.font_phase, "Game logic",                             WHITE, 8),
            (cfg.font_ui,    "   Timoté BOURLON",                         WHITE, 4),
            (cfg.font_ui,    "   Eliott BOISARD",                         WHITE, 4),
            (cfg.font_ui,    "   Tristan FLOGNY",                          WHITE, 4),
            (cfg.font_phase, "Direction graphique",                      WHITE, 8),
            (cfg.font_ui,    "   Tristan FLOGNY",                        WHITE,  4),
            (cfg.font_phase, "Song designer",                          WHITE, 8),
            (cfg.font_ui,     "  Maxence GATIGNOL",                       WHITE, 4),
            (cfg.font_phase, "Graphique designer",                        WHITE, 8),
            (cfg.font_ui,    "  Maxence GATIGNOL",                       WHITE, 4),
            (cfg.font_phase, "Réseau",                                   WHITE, 8),
            (cfg.font_ui,    "   Timoté BOURLON",                        WHITE,  4),

            (cfg.font_btn,   "STACK TECHNIQUE", ACCENT, 36),
            (cfg.font_phase, "Langage & moteur", GREY, 8),
            (cfg.font_ui,    "Python 3  +  Pygame", WHITE, 4),
            (cfg.font_phase, "Grilles hexagonales", GREY, 16),
            (cfg.font_ui,    "Algorithme maison (Sans librairie)", WHITE, 4),
            (cfg.font_phase, "Réseau", GREY, 16),
            (cfg.font_ui,    "Sockets TCP (Python standard library)", WHITE, 4),
            (cfg.font_phase, "Versioning", GREY, 16),
            (cfg.font_ui,    "GitHub", WHITE, 4),

            (cfg.font_btn,   "THÈMES GRAPHIQUES", ACCENT, 36),
            (cfg.font_ui,    "DEFAULT :  Taupes classiques", WHITE, 8),
            (cfg.font_ui,    "AGENTS  :  Super espions", WHITE, 4),

            (cfg.font_btn,   "REMERCIEMENTS", GOLD, 36),
            (cfg.font_ui,    "SUPINFO Promo 2025 (Goupe 1 Tours)", WHITE, 8),
            (cfg.font_ui,    "BoardGameGeek (Visual assets)", GREY, 4),
            (cfg.font_ui,    "Ravensburger (Official rules)", GREY, 4),
            (cfg.font_ui,    "Communauté Pygame", GREY, 4),
            (cfg.font_ui,    "& all beta testers", DIM, 4),
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 4:
                self.__scroll_y = max(0, self.__scroll_y - 24)
            elif event.button == 5:
                self.__scroll_y = min(self.__max_scroll, self.__scroll_y + 24)
            elif self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.set_running_f()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.__scroll_y = max(0, self.__scroll_y - 24)
            elif event.key == pygame.K_DOWN:
                self.__scroll_y = min(self.__max_scroll, self.__scroll_y + 24)

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, "CREDITS")

        cfg       = self._ui_config
        w, h      = screen.get_size()
        cx        = w // 2
        top       = int(h * cfg.spaceTilte) + cfg.header_h + 16
        bottom    = h - cfg.footer_h - 48
        clip_rect = pygame.Rect(0, top, w, bottom - top)

        screen.set_clip(clip_rect)

        y = top + 24 - self.__scroll_y
        for font, text, color, mt in self.__content:
            y += mt
            surf = font.render(text, True, color)
            screen.blit(surf, surf.get_rect(center=(cx, y)))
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
            pygame.draw.rect(screen, (100, 180, 255), pygame.Rect(w - 10, by, 6, bh),             border_radius=3)

        self.draw_back_btn(screen, "BACK")