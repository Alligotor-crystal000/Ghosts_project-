import pygame
FONT_TINY = pygame.font.SysFont("arial", 7, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 8, bold=True)
FONT_MEDIUM = pygame.font.SysFont("arial", 11, bold=True)
FONT_BIG = pygame.font.SysFont("georgia", 19, bold=True)
FONT_TITLE = pygame.font.SysFont("georgia", 50, bold=True)

def text(surface, value, font, color, pos):
    image = font.render(str(value), False, color)
    rect = image.get_rect(center=pos)
    surface.blit(image, rect)


def pixel_rect(surface, color, x, y, w, h):
    pygame.draw.rect(
        surface,
        color,
        (int(x), int(y), int(w), int(h))
    )
