import pygame
import os


_bg_original = None
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_background(screen):
    global _bg_original
    if _bg_original is None:
        _bg_original = pygame.image.load("ui/assets/bg/spy_bg.jpg").convert()
    return pygame.transform.smoothscale(_bg_original, screen.get_size())

def load_background_raw():
    global _bg_original
    if _bg_original is None:
        _bg_original = pygame.image.load("ui/assets/bg/spy_bg.jpg").convert()
    return _bg_original

def draw_background_zoomed(screen, bg_image, zoom):
    w, h = screen.get_size()
    scaled = pygame.transform.smoothscale_by(bg_image, zoom)
    ox = (w - scaled.get_width())  // 2
    oy = (h - scaled.get_height()) // 2
    screen.blit(scaled, (ox, oy))

def get_path(filename):
    return os.path.join(BASE_DIR, filename)

def scale_contain(surface, max_w, max_h):
    w, h = surface.get_size()
    if w == 0 or h == 0:
        return surface
    ratio = min(max_w / w, max_h / h)
    new_size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
    return pygame.transform.smoothscale(surface, new_size)

def dist2(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx*dx + dy*dy
