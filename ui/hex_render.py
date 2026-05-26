import math
import pygame


class HexRenderer:
    def __init__(self, director):
        self.__director = director

    @staticmethod
    def rotate_coords(q, r, steps):
        for _ in range(steps % 6):
            q, r = -r, q + r
        return q, r

    def hex_to_pixel(self, q, r, hex_size, offset_x, offset_y,
                     rotations=None, board_index=0):
        if rotations:
            steps = rotations[board_index]
            q, r = self.rotate_coords(q, r, steps)
        x = hex_size * (math.sqrt(3) * q + math.sqrt(3) / 2 * r) + offset_x
        y = hex_size * (3 / 2 * r) + offset_y
        return x, y

    @staticmethod
    def compute_layout(tiles, grid_rect, fit=0.82):
        cx = grid_rect.centerx
        cy = grid_rect.centery

        raw = []
        for t in tiles:
            q, r, _ = t.get_qrs()
            raw.append((math.sqrt(3) * q + math.sqrt(3) / 2 * r, 3 / 2 * r))

        raw_w = (max(p[0] for p in raw) - min(p[0] for p in raw)) + math.sqrt(3) * 2
        raw_h = (max(p[1] for p in raw) - min(p[1] for p in raw)) + 3

        hex_size = max(int(min(grid_rect.w * fit / raw_w,
                               grid_rect.h * fit / raw_h)), 1)

        pos_raw = []
        for t in tiles:
            q, r, _ = t.get_qrs()
            pos_raw.append((hex_size * (math.sqrt(3) * q + math.sqrt(3) / 2 * r),
                            hex_size * (3 / 2 * r)))

        hw = (math.sqrt(3) / 2) * hex_size
        hh = hex_size
        bbox_cx = (min(p[0] for p in pos_raw) - hw + max(p[0] for p in pos_raw) + hw) / 2
        bbox_cy = (min(p[1] for p in pos_raw) - hh + max(p[1] for p in pos_raw) + hh) / 2

        offset_x = cx - bbox_cx
        offset_y = cy - bbox_cy
        return hex_size, offset_x, offset_y

    def draw_hexagon(self, surface, color, center, hex_size,opacity=120, border_color=None, border_width=2):
        temp = pygame.Surface((hex_size * 2, hex_size * 2), pygame.SRCALPHA)
        points = [
            (hex_size + hex_size * math.cos(math.radians(60 * i - 30)),
             hex_size + hex_size * math.sin(math.radians(60 * i - 30)))
            for i in range(6)
        ]
        pygame.draw.polygon(temp, (*color, opacity), points)
        bc = (*border_color, 255) if border_color else self.__director.ui_config.white_color_100
        if border_width > 0:
            pygame.draw.polygon(temp, bc, points, border_width)
        surface.blit(temp, (center[0] - hex_size, center[1] - hex_size))