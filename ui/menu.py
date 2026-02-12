import pygame
from settings import settings_page

def menu_page(screen):
    clock = pygame.time.Clock()
    running = True
    font_title = pygame.font.Font(None, 80)
    font_btn = pygame.font.Font(None, 28)

    bg_image = pygame.image.load("assets/bg/spy_bg.png")
    bg_image = pygame.transform.scale(bg_image, (1200, 700))

    btn_texts = ["PLAY", "THEMES", "SETTINGS",  "CREDITS", "EXIT"]

    btn_rects = [
        pygame.Rect(100, 200, 300, 70),
        pygame.Rect(100, 290, 300, 70),
        pygame.Rect(100, 380, 300, 70),
        pygame.Rect(100, 470, 300, 70),
        pygame.Rect(100, 560, 300, 70)
    ]

    while running:
        mouse_pos = pygame.mouse.get_pos()
        mouse_clicked = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_clicked = True

        screen.blit(bg_image, (0, 0))

        title_surf = font_title.render("MENU", True, (240, 255, 255))
        screen.blit(title_surf, (100, 80))

        for i, rect in enumerate(btn_rects):

            glow = rect.inflate(12, 12)
            pygame.draw.rect(screen, (0, 200, 255, 0.1), glow, border_radius=20)


            color = (200, 255, 200) if rect.collidepoint(mouse_pos) else (131, 238, 255)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, (0, 255, 255), rect, 3)


            text_surf = font_btn.render(btn_texts[i], True, (0,0,0))
            text_rect = text_surf.get_rect(center=rect.center)
            screen.blit(text_surf, text_rect)

            if rect.collidepoint(mouse_pos) and mouse_clicked:
                if i == 0:
                    print("play")
                elif i == 1:
                    print("themes")
                elif i == 2:
                    settings_page(screen)
                elif i == 3:
                    print("credits")
                elif i == 4:
                    pygame.quit()
                    return

        pygame.display.flip()
        clock.tick(60)
