import pygame

def load_background(screen):
    bg = pygame.image.load("ui/assets/bg/spy_bg.png").convert()
    return pygame.transform.scale(bg, screen.get_size())

def load_background_raw(path="ui/assets/bg/spy_bg.png"):
    return pygame.image.load(path).convert()

def draw_background_zoomed(screen, bg_image, zoom):
    w, h = screen.get_size()
    scaled = pygame.transform.smoothscale_by(bg_image, zoom)
    ox = (w - scaled.get_width())  // 2
    oy = (h - scaled.get_height()) // 2
    screen.blit(scaled, (ox, oy))
