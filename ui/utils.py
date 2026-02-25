import pygame

_bg_original = None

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
