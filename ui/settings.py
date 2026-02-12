import pygame
def settings_page(screen):
    clock = pygame.time.Clock()
    font_title = pygame.font.Font(None, 80)
    font = pygame.font.Font(None, 32)
    running = True

    bg_image = pygame.image.load("assets/bg/spy_bg.png")
    bg_image = pygame.transform.scale(bg_image, screen.get_size())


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

        title = font_title.render("SETTINGS", True, (255, 255, 255))
        title_rect = title.get_rect(center=(600, 200))

        screen.blit(title, title_rect)


        opt_texts = ["Language : Français", "Volume : 75%", "Fullscreen : Off"]
        for i, text in enumerate(opt_texts):
            txt_surf = font.render(text, True, (200, 220, 255))
            screen.blit(txt_surf, (400, 350 + i*60))


        back_rect = pygame.Rect(450, 550, 300, 70)
        color = (180, 120, 255) if back_rect.collidepoint(mouse_pos) else (120, 80, 200)
        pygame.draw.rect(screen, color, back_rect, border_radius=15)
        pygame.draw.rect(screen, (180, 140, 255), back_rect, 4, border_radius=15)
        back_txt = font.render("Return", True, (255, 255, 255))
        screen.blit(back_txt, (back_rect.centerx-55, back_rect.centery-20))

        if back_rect.collidepoint(mouse_pos) and mouse_clicked:
            return

        pygame.display.flip()
        clock.tick(60)
