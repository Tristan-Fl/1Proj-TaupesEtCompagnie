import pygame
import sys
from menu import menu_page

pygame.init()

screen = pygame.display.set_mode((1200, 700))
pygame.display.set_caption("Taupes et Compagnies")

title_font = pygame.font.Font(None, 48)
text_font = pygame.font.Font(None, 24)


bg_image = pygame.image.load("assets/bg/spy_bg.png")
bg_image = pygame.transform.scale(bg_image, (1200, 700))

def welcome_page():
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running = False

        screen.blit(bg_image, (0, 0))

        title_text = title_font.render("Taupes et Compagnies", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(600, 150))
        screen.blit(title_text, title_rect)

        enter_text = text_font.render("appuyez sur une touche pour entrer...", True, (255, 255, 255))
        enter_rect = enter_text.get_rect(center=(600, 400))
        screen.blit(enter_text, enter_rect)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    welcome_page()
    menu_page(screen)
