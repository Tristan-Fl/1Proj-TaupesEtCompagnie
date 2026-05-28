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
            (cfg.font_btn, self._director.trad.get_credit_trans('original_game'), gold, 0, 0),
            (cfg.font_phase, self._director.trad.get_credit_trans('tpc'), white, 8, 0),
            (cfg.font_ui, "© Virginia Charves & Bertram Kaes", grey, 4, 0),
            (cfg.font_ui, f"{self._director.trad.get_credit_trans('edited_by')} Ravensburger", grey, 4, 0),

            (cfg.font_btn, self._director.trad.get_credit_trans('customers'), accent, 36, 0),
            (cfg.font_phase, "Smart Kids", white, 8, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('adaptation'), grey, 4, 15),

            (cfg.font_btn, self._director.trad.get_credit_trans('team'), accent, 36, 0),
            (cfg.font_phase, self._director.trad.get_credit_trans('project_leader'), white, 8, 0),
            (cfg.font_ui, "Timoté BOURLON", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('game_logique'), white, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", grey, 4, 15),
            (cfg.font_ui, "Timoté BOURLON", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('director_ui'), white, 8, 0),
            (cfg.font_ui, "Tristan FLOGNY", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('song_designer'), white, 8, 0),
            (cfg.font_ui, "Maxence GATIGNOL", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('graphique_designer'), white, 8, 0),
            (cfg.font_ui, "Maxence GATIGNOL", grey, 4, 15),
            (cfg.font_ui, "Tristan FLOGNY", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('network'), white, 8, 0),
            (cfg.font_ui, "Timoté BOURLON", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('ai'), white, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('translation'), white, 8, 0),
            (cfg.font_ui, "Eliott BOISARD", grey, 4, 15),

            (cfg.font_btn, self._director.trad.get_credit_trans('technical_stack'), accent, 36, 0),

            (cfg.font_phase, self._director.trad.get_credit_trans('language_engine'), white, 8, 0),
            (cfg.font_ui, "Python 3 + Pygame", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('hexagonal_grids'), white, 16, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('homemade_algorithm'), grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('network'), white, 16, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('tcp_sockets'), grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('versioning'), white, 16, 0),
            (cfg.font_ui, "GitHub", grey, 4, 15),

            (cfg.font_phase, self._director.trad.get_credit_trans('documentation'), white, 4, 0),
            (cfg.font_ui, "Sphinx", grey, 4, 15),

            (cfg.font_btn, self._director.trad.get_credit_trans('graphical_themes'), accent, 36, 0),

            (cfg.font_ui, self._director.trad.get_credit_trans('default_theme'), white, 8, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('classic_taupes'), grey, 8, 15),

            (cfg.font_ui, self._director.trad.get_credit_trans('agents'), white, 4, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('spies'), grey, 4, 15),

            (cfg.font_btn, self._director.trad.get_credit_trans('award'), gold, 36, 0),

            (cfg.font_ui, "SUPINFO Promo 2025 (Group 1 Tours)", white, 8, 0),
            (cfg.font_ui, f"BoardGameGeek ({self._director.trad.get_credit_trans('visual_assets')})", grey, 4, 0),
            (cfg.font_ui, f"Ravensburger ({self._director.trad.get_credit_trans('official_rules')})", grey, 4, 0),
            (cfg.font_ui, "Pygame Community", grey, 4, 0),
            (cfg.font_ui, f"{self._director.trad.get_credit_trans('sound_effects')} https://www.zapsplat.com", grey, 4,
             0),
            (cfg.font_ui, self._director.trad.get_credit_trans('beta_testers'), dim, 4, 0),

            (cfg.font_ui, self._director.trad.get_credit_trans('school_project_1'), grey, 36, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('school_project_2'), grey, 4, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('school_project_3'), grey, 4, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('school_project_4'), grey, 4, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('school_project_5'), grey, 4, 0),
            (cfg.font_ui, self._director.trad.get_credit_trans('school_project_6'), grey, 4, 0),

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