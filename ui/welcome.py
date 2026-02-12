import pygame
import sys
from menu import menu_page

pygame.init()

screen = pygame.display.set_mode((1200, 700))
pygame.display.set_caption("Taupes et Compagnies")

title_font = pygame.font.Font(None, 90)
text_font = pygame.font.Font(None, 32)


def welcome_page():
    clock = pygame.time.Clock()
    running = True
    alpha = 0

    bg_image = pygame.image.load("assets/bg/spy_bg.png")
    bg_image = pygame.transform.scale(bg_image, (1200, 700))


    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running = False

        screen.blit(bg_image, (0, 0))

        title_surf = title_font.render("TAUPES ET COMPAGNIES", True, (240, 255, 255))
        title_rect = title_surf.get_rect(center=(600, 250))
        screen.blit(title_surf, title_rect)


        alpha = (alpha + 1.5) % 255
        msg_surf = text_font.render("Press a key to enter...", True, (240, 255, 255))
        msg_surf.set_alpha(alpha)
        msg_rect = msg_surf.get_rect(center=(600, 500))
        screen.blit(msg_surf, msg_rect)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    welcome_page()
    menu_page(screen)
