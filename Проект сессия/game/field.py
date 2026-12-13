import pygame

from game.settings import *
from game.drawing import pixel_rect, text, FONT_SMALL

def cell_x(row, col):
    return GRID_X + row * ROW_SKEW + col * CELL_W


def cell_from_mouse(pos):
    mx, my = pos

    row = int((my - GRID_Y) // CELL_H)

    if not 0 <= row < GRID_ROWS:
        return None

    col = int(
        (mx - GRID_X - row * ROW_SKEW) // CELL_W
    )

    if not 0 <= col < GRID_COLS:
        return None

    x = cell_x(row, col)

    if not (x <= mx < x + CELL_W):
        return None

    return row, col

def cell_is_occupied(row, col, cannons, traps, salt_trails, garlic_bombs, souls_lanterns):
    return (
        any(c.row == row and c.col == col for c in cannons)
        or
        any(t.row == row and t.col == col for t in traps)
        or
        any(s.row == row and s.col == col for s in salt_trails)
        or
        any(g.row == row and g.col == col for g in garlic_bombs)
        or
        any(l.row == row and l.col == col for l in souls_lanterns)
    )

# ФОН
def draw_background(surface, elapsed_time):

    surface.fill((52, 28, 2))


# ПОМЕСТЬЕ
def draw_manor(surface):

    # Тень
    pixel_rect(surface, (22, 24, 32), 4, 276, 83, 15)

    # Основное здание
    pixel_rect(surface, (48, 40, 54), 0, 112, 83, 165)

    pixel_rect(surface, (72, 57, 65), 0, 112, 83, 6)

    pixel_rect(surface, (32, 29, 43), 77, 112, 8, 165)

    # Каменный фундамент
    pixel_rect(surface, (80, 69, 68), 0, 272, 84, 10)

    pixel_rect(surface, (111, 91, 76), 0, 272, 84, 3)

    # Главная крыша
    pygame.draw.polygon(
        surface,
        (32, 26, 43),
        [(0, 115), (42, 65), (87, 115)]
    )

    pygame.draw.polygon(
        surface,
        (76, 51, 66),
        [(0, 115), (42, 65), (42, 78), (10, 115)]
    )

    # Башенка
    pixel_rect(surface, (55, 43, 60), 12, 83, 26, 36)

    pygame.draw.polygon(
        surface,
        (30, 25, 43),
        [(7, 86), (25, 51), (43, 86)]
    )

    pixel_rect(surface, (112, 77, 75), 24, 61, 3, 19)

    # Окна
    for wx, wy in [(9, 143), (52, 143), (9, 193)]:

        pixel_rect(surface, (19, 20, 32), wx, wy, 19, 27)

        pixel_rect(
            surface,
            (178, 136, 78),
            wx + 3, wy + 3, 13, 21
        )

        pixel_rect(
            surface,
            (58, 46, 55),
            wx + 6, wy + 3, 7, 21
        )

        pixel_rect(
            surface,
            (105, 78, 67),
            wx + 8, wy + 3, 2, 21
        )

        pixel_rect(
            surface,
            (105, 78, 67),
            wx + 3, wy + 12, 13, 2
        )

    # Дверь
    pixel_rect(surface, (22, 19, 30), 30, 216, 39, 59)
    pixel_rect(surface, (102, 70, 63), 34, 220, 31, 55)
    pixel_rect(surface, (40, 31, 43), 38, 224, 23, 51)

    pixel_rect(surface, GOLD, 57, 244, 3, 3)

    # Табличка
    pixel_rect(surface, (26, 22, 33), 8, 169, 69, 13)

    text(
        surface,
        "NO GHOSTS!",
        FONT_SMALL,
        (218, 180, 130),
        (42, 175)
    )

    # Граница особняка
    pixel_rect(
        surface,
        (120, 78, 105),
        MANOR_LIMIT, 112, 2, GROUND_Y - 112
    )


# ИГРОВОЕ ПОЛЕ

def draw_grid(surface, active=False):

    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):

            x = cell_x(row, col)
            y = GRID_Y + row * CELL_H

            color = (
                (49, 81, 48)
                if (row + col) % 2 == 0
                else (57, 88, 50)
            )

            pixel_rect(
                surface,
                color,
                x, y, CELL_W, CELL_H
            )

            # Границы участков
            pygame.draw.rect(
                surface,
                (74, 106, 60),
                (x, y, CELL_W, CELL_H),
                1
            )

            # Маленькие детали травы
            pixel_rect(
                surface,
                (76, 112, 59),
                x + 9, y + 9, 2, 2
            )

            pixel_rect(
                surface,
                (76, 112, 59),
                x + 34, y + 29, 2, 2
            )

    if active:
        pygame.draw.rect(
            surface,
            GOLD,
            (
                GRID_X,
                GRID_Y,
                GRID_COLS * CELL_W + ROW_SKEW * 4,
                GRID_ROWS * CELL_H
            ),
            1
        )
