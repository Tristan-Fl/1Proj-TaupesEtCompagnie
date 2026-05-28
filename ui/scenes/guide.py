import pygame
from ui.scenes.base_scene import BaseScene


class GuideScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = [self._director.trad.get_ui_word("before"),
                             "1 / 3",
                             self._director.trad.get_ui_word("after")]
        self.__btn_offsets = [0.0] * len(self.__btn_labels)
        self.__btn_rects = []

        self.__current_lang = self._director.trad.get_language()
        self.__manual_images = self.load_manual_images()
        self.__current_page = 0

    def go_back(self):
        self._director.audio.play_sfx("click")
        self._director.change_scene("main")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(mouse_pos):
                    if i == 0:
                        self._director.audio.play_sfx("click")
                        if self.__current_page <= 0:
                            self.__current_page = 2
                        else:
                            self.__current_page -= 1
                    elif i == 2:
                        self._director.audio.play_sfx("click")
                        if self.__current_page >= 2:
                            self.__current_page = 0
                        else:
                            self.__current_page += 1

            if self._back_rect.collidepoint(mouse_pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.change_scene("main")

    def load_manual_images(self):
        images = []
        lang = self._director.trad.get_language()
        for num in range(1, 4):
            key = f'{num}_{lang}'
            path = self._director.ui_config.asset_files[key]
            images.append(pygame.image.load(path).convert_alpha())
        return images

    def draw(self, screen):
        current_lang = self._director.trad.get_language()
        if current_lang != self.__current_lang:
            self.__current_lang = current_lang
            self.__manual_images = self.load_manual_images()
            self.__btn_labels[0] = self._director.trad.get_ui_word("before")
            self.__btn_labels[2] = self._director.trad.get_ui_word("after")

        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, "GUIDE")

        w, h = screen.get_size()

        self.__btn_left_rects = []
        self.__btn_right_rects = []

        # Largeur calculée depuis le ratio de l'image originale
        orig = self.__manual_images[self.__current_page]
        orig_w, orig_h = orig.get_size()
        img_w = int(h * orig_w / orig_h)

        cy = h // 2
        arrow_size = 40

        # Image centrée sur le quart droit, flèches de chaque côté
        img_x_center = w - img_w // 2
        half_img_w = img_w // 2

        left_rect = pygame.Rect(img_x_center - half_img_w - 20, cy - arrow_size // 2, arrow_size, arrow_size)
        right_rect = pygame.Rect(img_x_center + half_img_w + 20, cy - arrow_size // 2, arrow_size, arrow_size)

        self.__btn_left_rects.append(left_rect)
        self.__btn_right_rects.append(right_rect)

        scaled = pygame.transform.smoothscale(orig, (img_w, h))
        screen.blit(scaled, scaled.get_rect(center=(img_x_center, cy)))

        self.__btn_labels[1] = f"{self.__current_page + 1} / 3"
        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)
        self.draw_back_btn(screen, self._director.trad.get_ui_word('back'))