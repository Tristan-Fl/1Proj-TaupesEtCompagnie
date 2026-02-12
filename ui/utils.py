import pygame

def load_background(screen):
    bg = pygame.image.load("ui/assets/bg/spy_bg.png")
    return pygame.transform.scale(bg, screen.get_size())