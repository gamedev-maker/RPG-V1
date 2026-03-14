import pygame
from settings import WIDTH, HEIGHT

def draw_text_centered_alpha(screen, text, font, text_color, border_color, y, alpha):
    text_width, _ = font.size(text)
    x = (WIDTH // 2) - (text_width // 2)
    for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
        border = font.render(text, True, border_color)
        border.set_alpha(alpha)
        screen.blit(border, (x+dx, y+dy))
    render = font.render(text, True, text_color)
    render.set_alpha(alpha)
    screen.blit(render, (x, y))

def draw_button_alpha(screen, font_button, text, y_pos, alpha, is_fading):
    if alpha <= 0: return False
    mouse_pos = pygame.mouse.get_pos()
    button_rect = pygame.Rect(WIDTH//2 - 100, y_pos, 200, 40)
    color = (200, 200, 200)
    
    if button_rect.collidepoint(mouse_pos) and alpha > 200:
        color = (255, 255, 255)
        if pygame.mouse.get_pressed()[0] and not is_fading:
            return True
            
    s = pygame.Surface((200, 40)); s.set_alpha(alpha); s.fill(color)
    border_s = pygame.Surface((208, 48)); border_s.set_alpha(alpha); border_s.fill((0,0,0))
    
    screen.blit(border_s, (button_rect.x - 4, button_rect.y - 4))
    screen.blit(s, button_rect)
    
    text_render = font_button.render(text, True, (0,0,0))
    text_render.set_alpha(alpha)
    text_rect = text_render.get_rect(center=button_rect.center)
    screen.blit(text_render, text_rect)
    return False

def draw_generic_button(screen, text, x, y, w, h, font, is_fading):
    mouse_pos = pygame.mouse.get_pos()
    rect = pygame.Rect(x, y, w, h)
    color = (200, 200, 200)
    if rect.collidepoint(mouse_pos):
        color = (255, 255, 255)
        if pygame.mouse.get_pressed()[0] and not is_fading:
            pygame.time.delay(150)
            return True
    pygame.draw.rect(screen, (0,0,0), rect.inflate(4,4))
    pygame.draw.rect(screen, color, rect)
    text_render = font.render(text, True, (0,0,0))
    text_rect = text_render.get_rect(center=rect.center)
    screen.blit(text_render, text_rect)
    return False

def draw_health_bar(screen, x, y, health):
    pygame.draw.rect(screen, (30, 30, 30), (x+3, y+3, 200, 20))
    ratio = max(0, health / 100)
    color = (0, 200, 0) if ratio > 0.5 else (200, 0, 0)
    pygame.draw.rect(screen, color, (x, y, 200 * ratio, 20))
    pygame.draw.rect(screen, (255, 255, 255), (x, y, 200, 20), 2)