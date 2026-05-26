import pygame
import math

class UIRenderer:
    def __init__(self, director, game_manager, images, bg_widgets, bg_player, icon_quit, icon_settings, player_names, n_boards):
        self._director = director
        self._ui_config = director.ui_config

        self.__gameManager = game_manager
        self.__IMAGES = images

        cfg = self._ui_config

        self.__bg_widgets = bg_widgets
        self.__bg_player = bg_player

        self.__icon_quit = icon_quit
        self.__icon_settings = icon_settings

        self.__player_names = player_names
        self.__n_boards = n_boards

        self.__disk_rects = []

        self.__pass_turn_rect = pygame.Rect(cfg.black_color_0)

        self.__confirm_yes_rect = pygame.Rect(cfg.black_color_0)
        self.__confirm_no_rect = pygame.Rect(cfg.black_color_0)

        self.__quit_rect = pygame.Rect(6, (cfg.header_h - 36) // 2, 36, 36)
        self.__set_rect = pygame.Rect(50, (cfg.header_h - 36) // 2, 36, 36)

        self.__blink_visible = True

        self.__lbl = pygame.font.Font(None, 20).render(self._director.trad.get_ui_word('board'), True, cfg.game_progress_on)

    def draw_icon_btn(self, screen, icon, rect, mouse):
        if icon:
            img = pygame.transform.smoothscale(icon, (rect.width, rect.height))
            img.fill(self._director.ui_config.white_color_100, special_flags=pygame.BLEND_RGB_MAX)
            screen.blit(img, rect.topleft)
        else:
            col = self._director.ui_config.white_color_100 if rect.collidepoint(mouse) else self._director.ui_config.game_btn_normal
            pygame.draw.rect(screen, (20, 20, 35), rect, border_radius=6)
            pygame.draw.rect(screen, col, rect, 2, border_radius=6)

    # Header avec QUIT + SET + PLACEMENT
    def draw_header(self, screen, rect, mouse):

        # Boutons QUIT / SET icons
        self.draw_icon_btn(screen, self.__icon_quit, self.__quit_rect, mouse)
        self.draw_icon_btn(screen, self.__icon_settings, self.__set_rect, mouse)

        # Bannière de phase centrée
        phase = self.__gameManager.get_phase()
        label, color = self._ui_config.PHASE_LABELS.get(phase, (phase, (200, 200, 200)))
        bw, bh = 440, 44
        box = pygame.Rect(0, 0, bw, bh)
        box.center = (screen.get_width() // 2, rect.centery)
        banner_surf = pygame.Surface((bw, bh), pygame.SRCALPHA)

        if self.__bg_widgets:
            scaled = pygame.transform.smoothscale(self.__bg_widgets, (bw, bh))
            banner_surf.blit(scaled, (0, 0))

        banner_surf.set_alpha(255)
        mask = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(mask, self._director.ui_config.white_color_100, (0, 0, bw, bh), border_radius=8)
        banner_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        screen.blit(banner_surf, box.topleft)

        if self._ui_config.current_theme != "DEFAULT":
            pygame.draw.rect(screen, color, box, 2, border_radius=8)
        lbl = self._ui_config.font_phase.render(label, True, color)
        screen.blit(lbl, lbl.get_rect(center=box.center))

    def draw_hex_step(self, surface, cx, cy, r, number, state, font):
        pts = []
        for i in range(6):
            a = math.radians(90 + 60 * i)
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))

        if state == "done":
            pygame.draw.polygon(surface, self._ui_config.geme_edge_done, pts)
            lbl = font.render(str(number), True, self._ui_config.game_edge_current)
        elif state == "current":
            pygame.draw.polygon(surface, self._ui_config.game_edge_current, pts)
            pygame.draw.polygon(surface, self._ui_config.game_edge_done, pts, 2)
            lbl = font.render(str(number), True, self._ui_config.game_edge_done)
        else:
            pygame.draw.polygon(surface, self._ui_config.game_edge_next, pts)
            pygame.draw.polygon(surface, self._ui_config.game_edge_done, pts, 1)
            lbl = font.render(str(number), True, self._ui_config.game_edge_done)

        surface.blit(lbl, lbl.get_rect(center=(int(cx), int(cy))))

    def draw_left_panel(self, screen, rect):
        # Valeurs
        level, max_l = self.__gameManager.get_current_level(), self.__n_boards

        # Chargement du style
        cfg = self._ui_config

        # Geométrie
        hex_r = min(18, (rect.width - 16) // 2)
        connector_h = 22
        step_h = int(hex_r * 2.1) + connector_h
        total_h = step_h * max_l - connector_h

        # Centrage vertical
        label_h = 28
        counter_h = 22
        used_h = label_h + total_h + counter_h + 24

        y_start = rect.y + max(16, (rect.height - used_h) // 2)

        hex_top = y_start + label_h + hex_r + 4
        counter_y = hex_top + (max_l - 1) * step_h + hex_r + 12

        # Box calée sur le contenu + padding vertical
        pad = 5
        panel_w = rect.width - 75
        panel_x = rect.x - panel_w + 125
        panel_y = y_start - pad - 10
        panel_h = (counter_y + 30) - panel_y + pad

        # cx centré sur le fond noir
        cx = panel_x + panel_w // 2

        # Fond
        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)

        if self.__bg_widgets:
            rotated = pygame.transform.rotate(self.__bg_widgets, 90)

            if self._ui_config.current_theme == "DEFAULT":
                big_w = int(panel_w)
                big_h = int(panel_h)
                scaled = pygame.transform.smoothscale(rotated, (big_w, big_h))
                ox = (big_w - panel_w) // 2
                oy = (big_h - panel_h) // 2
                panel_surf.blit(scaled, (-ox, -oy))
            else:
                scaled = pygame.transform.smoothscale(rotated, (panel_w, panel_h))
                panel_surf.blit(scaled, (0, 0))

        mask = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(mask, self._director.ui_config.white_color_100, (0, 0, panel_w, panel_h), border_radius=12)
        panel_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        screen.blit(panel_surf, (panel_x, panel_y))

        # Board
        screen.blit(self.__lbl, self.__lbl.get_rect(center=(cx, y_start + 8)))

        for i in range(max_l):
            board_num = i + 1
            cy_hex = hex_top + i * step_h

            color = cfg.game_progress_on

            # Connecteur avant l'hexagone
            if i > 0:
                cy_prev = cy_hex - step_h
                line_y1 = int(cy_prev + hex_r + 2)
                line_y2 = int(cy_hex - hex_r - 2)
                pygame.draw.line(screen, color,(cx, line_y1), (cx, line_y2), 2)

            # État de l'hexagone
            if board_num < level:
                state = "done"
            elif board_num == level:
                state = "current"
            else:
                state = "todo"

            self.draw_hex_step(screen, cx, cy_hex, hex_r, board_num, state, cfg.font_step)

        # Compteur X & Y
        counter_y = hex_top + (max_l - 1) * step_h + hex_r + 12
        ctr = cfg.font_counter.render(f"{level}  /  {max_l}", True, color)
        screen.blit(ctr, ctr.get_rect(center=(cx, counter_y)))

    # Panneau disque
    def draw_right_panel(self, screen, rect):
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        screen.blit(surf, rect.topleft)

        player = self.__gameManager.get_current_player()
        disks = player.get_disk_list()
        phase = self.__gameManager.get_phase()
        active_val = self.__gameManager.get_disk_value()
        mouse_pos = pygame.mouse.get_pos()
        self.__disk_rects = []

        if disks is None:
            return

        if active_val is not None and phase in ("SELECT_PAWN", "MOVE", "END_TURN"):
            big = min(rect.width - 40, 100)
            br = pygame.Rect(rect.x + (rect.width - big) // 2, rect.y + 35, big, big)
            key = f'D{active_val}'
            if key in self.__IMAGES:
                screen.blit(pygame.transform.smoothscale(self.__IMAGES[key], (big, big)), br.topleft)
            else:
                # Fallback texte si le sprite n'est pas disponible
                screen.blit(self._ui_config.font_phase.render(f"VALUE  {active_val}", True, (255, 210, 80)),
                        self._ui_config.font_phase.render(f"VALUE  {active_val}", True, (255, 210, 80)).get_rect(
                            centerx=rect.x + rect.width // 2, top=br.bottom + 6))
        else:
            # Grille de disques (1 par ligne)
            disk_size = min(75, rect.width - 20)
            padding = 10
            per_row = 1
            total_row_w = per_row * disk_size + (per_row - 1) * padding
            sx = rect.x + (rect.width - total_row_w) // 2
            sy = rect.y + 38

            for i, disk in enumerate(disks):
                col, row = i % per_row, i // per_row
                dx = sx + col*(disk_size+padding)
                dy = sy + row*(disk_size+padding)
                disk_rect = pygame.Rect(dx, dy, disk_size, disk_size)
                self.__disk_rects.append((disk_rect, i))

                hovered = disk_rect.collidepoint(mouse_pos)
                clickable = phase == "WAIT_DISK" and disk.is_hidden()

                if hovered:
                    # Surbrillance au survol (uniquement en phase de sélection de disque)
                    glow = pygame.Surface((disk_size + 10, disk_size + 10), pygame.SRCALPHA)
                    screen.blit(glow, (dx - 5, dy - 5))
                    pygame.Rect(dx - 3, dy - 3, disk_size + 6, disk_size + 6)
                key = 'D_return' if disk.is_hidden() else f'D{disk.get_value()}'
                if key in self.__IMAGES:
                    if hovered and clickable:
                        # Zoom au survol
                        zoom = disk_size + 12
                        img = pygame.transform.smoothscale(self.__IMAGES[key], (zoom, zoom))
                        screen.blit(img, (dx - 6, dy - 6))
                    else:
                        img = pygame.transform.smoothscale(self.__IMAGES[key], (disk_size, disk_size))
                        screen.blit(img, (dx, dy))
                else:
                    surf = pygame.Surface((disk_size, disk_size), pygame.SRCALPHA)
                    screen.blit(surf, (dx, dy))

    # Footer cartes joueur + PASS TURN
    def draw_footer(self, screen, rect):
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        screen.blit(surf, rect.topleft)

        cfg = self._ui_config
        players = self.__gameManager.get_players()
        n = len(players)

        pass_btn_w = 160
        usable_w = rect.width - pass_btn_w - 24
        card_w = (usable_w - (n - 1) * 8) // n
        card_h = rect.height - 16
        pad_y = rect.y + 8

        pawn_keys = {0: 'Red', 1: 'Blue', 2: 'Green', 3: 'Yellow'}

        for i, player in enumerate(players):
            active = (i == self.__gameManager.get_current_player().get_id())
            p_color = cfg.dead_color if player.is_eliminated() else cfg.player_colors[i]
            cx = rect.x + 8 + i * (card_w + 8)
            box = pygame.Rect(cx, pad_y, card_w, card_h)

            pygame.draw.rect(screen, cfg.game_card_player if active else cfg.game_card_idle, box, border_radius=8)

            if self.__bg_player:
                scaled = pygame.transform.smoothscale(self.__bg_player, (card_w, card_h))

                card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
                card_surf.blit(scaled, (0, 0))

                mask = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
                pygame.draw.rect(mask, self._director.ui_config.white_color_100, (0, 0, card_w, card_h), border_radius=8)
                card_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

                screen.blit(card_surf, box.topleft)

            pygame.draw.rect(screen, p_color, box, 2, border_radius=8)

            # Image du playeur côté droit
            icon_size = card_h - 12
            pawn_key = pawn_keys.get(i, 'Red')
            icon_x = cx + card_w - icon_size - 6
            icon_y = pad_y + 6

            if pawn_key in self.__IMAGES:
                icon = pygame.transform.smoothscale(self.__IMAGES[pawn_key], (icon_size, icon_size))
                # Gris s'il est éliminé
                if player.is_eliminated():
                    icon.set_alpha(80)
                screen.blit(icon, (icon_x, icon_y))
            else:
                # Fallback cercle de la couleur du joueur
                pygame.draw.circle(
                    screen, p_color,
                    (icon_x + icon_size // 2, icon_y + icon_size // 2),
                    icon_size // 2 - 2
                )

            pawn_count = len(player.get_pawn_list())

            numb = self._ui_config.font_ui.render(str(pawn_count) + " x ",True,(100, 100, 130))
            numb_x = cx + card_w - icon_size - 28
            numb_y = (icon_y + icon_size) - numb.get_height()

            screen.blit(numb, (numb_x, numb_y))

            # Texte côté gauche
            text_max_x = icon_x - 6

            # Pastille couleur + nom
            dot_x, dot_y = cx + 14, pad_y + 16
            pygame.draw.circle(screen, p_color, (dot_x, dot_y), 6)

            nm = self._ui_config.font_ui.render(self.__player_names[i], True, p_color)
            # Clip si le nom déborde
            nm_rect = nm.get_rect(left=cx + 26, centery=dot_y)
            if nm_rect.right > text_max_x:
                clip = pygame.Rect(nm_rect.left, nm_rect.top, text_max_x - nm_rect.left, nm_rect.height)
                screen.set_clip(clip)
            screen.blit(nm, nm_rect)
            screen.set_clip(None)

            status_y = pad_y + 30
            if player.is_eliminated():
                lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('eliminated'), True, cfg.eliminated_color)
            elif active:
                if self.__blink_visible:
                    lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('your_turn'), True, cfg.your_turn_color_on)
                else:
                    lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('waiting'), True, cfg.game_card_player)
            else:
                lbl = cfg.font_ui.render(self._director.trad.get_ui_word('waiting'), True, cfg.game_waiting)

            screen.blit(lbl, (cx + 26, status_y))

            # Bouton PASS TURN
            bx = rect.right - pass_btn_w - 8
            btn = pygame.Rect(bx, pad_y, pass_btn_w, card_h)

            can_pass = self.__gameManager.get_can_pass()

            btn_surf = pygame.Surface((pass_btn_w, card_h), pygame.SRCALPHA)
            pygame.draw.rect(btn_surf, self._ui_config.game_btn_pass_turn_bg if can_pass else (20, 20, 35, 180), (0, 0, pass_btn_w, card_h), border_radius=8)
            pygame.draw.rect(btn_surf, self._ui_config.game_btn_pass_turn, (0, 0, pass_btn_w, card_h), 2, border_radius=8)
            screen.blit(btn_surf, btn.topleft)

            lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('pass_turn'), True, self._ui_config.game_btn_pass_turn)
            screen.blit(lbl, lbl.get_rect(center=btn.center))
            self.__pass_turn_rect = btn

    def draw_quit_popup(self, screen):
        """
        Affiche une popup de confirmation de quitte par-dessus la scène (overlay semi-opaque).
        Les rects YES/NO sont mis à jour ici pour la détection de clic dans handle_event.
        """
        w, h = screen.get_size()

        cfg = self._ui_config

        # Overlay sombre
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        # Boîte de dialogue centrée
        bw2, bh2 = 520, 260
        box = pygame.Rect(0, 0, bw2, bh2)

        box.center = (w // 2, h // 2)

        # Fond menu dans la popup
        raw_path = self._ui_config.asset_files['BG_sad']
        bg_path = self._utils.get_path(raw_path)

        if os.path.isfile(bg_path):
            popup_bg = pygame.image.load(bg_path).convert()

            # Scale "cover" pour remplir tout le rectangle sans bandes noires
            iw, ih = popup_bg.get_size()
            ratio = max(bw2 / iw, bh2 / ih)

            nw, nh = int(iw * ratio), int(ih * ratio)
            popup_bg = pygame.transform.smoothscale(popup_bg, (nw, nh))

            # Crop centré
            crop_x = (nw - bw2) // 2
            crop_y = (nh - bh2) // 2

            popup_bg = popup_bg.subsurface((crop_x, crop_y, bw2, bh2))

            # Surface arrondie
            bg_surf = pygame.Surface((bw2, bh2), pygame.SRCALPHA)

            # Fond arrondi
            pygame.draw.rect(
                bg_surf,
                self._director.ui_config.white_color_100,
                (0, 0, bw2, bh2),
                border_radius=14
            )

            # Blit image
            bg_surf.blit(popup_bg, (0, 0))

            # Masque arrondi propre
            mask = pygame.Surface((bw2, bh2), pygame.SRCALPHA)
            pygame.draw.rect(
                mask,
                self._director.ui_config.white_color_100,
                (0, 0, bw2, bh2),
                border_radius=14
            )

            bg_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

            screen.blit(bg_surf, box.topleft)

        else:
            pygame.draw.rect(screen, cfg.game_popup_bg, box, border_radius=14)

        pygame.draw.rect(screen, cfg.game_popup_border, box, 2, border_radius=14)

        msg = cfg.font_popup.render(self._director.trad.get_ui_word('are_you_sure'), True, self._director.ui_config.white_color_100)
        msg_rect = msg.get_rect(center=(w // 2, box.top + 70))

        shadow = cfg.font_popup.render(self._director.trad.get_ui_word('are_you_sure'), True, (0, 0, 0))
        screen.blit(shadow, (msg_rect.x + 2, msg_rect.y + 2))
        screen.blit(msg, msg_rect)

        bw3, bh3 = 140, 48

        # Bouton YES
        self.__confirm_yes_rect = pygame.Rect(0, 0, bw3, bh3)
        self.__confirm_yes_rect.center = (w // 2 - 95, box.top + 185)

        # Bouton NO
        self.__confirm_no_rect = pygame.Rect(0, 0, bw3, bh3)
        self.__confirm_no_rect.center = (w // 2 + 95, box.top + 185)

        mouse = pygame.mouse.get_pos()

        for rect, label in ((self.__confirm_yes_rect,self._director.trad.get_ui_word('yes')), (self.__confirm_no_rect, self._director.trad.get_ui_word('no'))):

            hovered = rect.collidepoint(mouse)

            # Fond style menu
            btn_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)

            pygame.draw.rect(btn_surf,(20, 20, 35, 180), (0, 0, rect.width, rect.height), border_radius=10)
            pygame.draw.rect(btn_surf, (140, 140, 160),(0, 0, rect.width, rect.height),2, border_radius=10)
            if hovered:
                pygame.draw.rect(btn_surf, self._director.ui_config.white_color_100,(0, 0, rect.width, rect.height), 2, border_radius=10)

            screen.blit(btn_surf, rect.topleft)

            txt = self._ui_config.font_ui.render(label, True, self._director.ui_config.white_color_100)
            screen.blit(txt, txt.get_rect(center=rect.center))