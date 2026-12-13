import pygame

from game.settings import *
from game.drawing import *
from game.assets import menu_image, garlic_image, souls_lantern_image
from game.effects import draw_coin_icon
from game.field import *
from game.weapons import *

def draw_menu_button(surface, rect, label):
    mouse_pos = pygame.mouse.get_pos()
    mouse_pos = (
        mouse_pos[0] // SCALE,
        mouse_pos[1] // SCALE
    )

    hovered = rect.collidepoint(mouse_pos)

    if hovered:
        border = (255, 218, 140)
        fill = (103, 72, 48)
        inner = (132, 94, 57)
    else:
        border = (154, 119, 78)
        fill = (57, 43, 38)
        inner = (77, 55, 43)

    # Внешняя рамка
    pygame.draw.rect(surface, (25, 20, 25), rect)

    # Основная рамка
    pygame.draw.rect(
        surface,
        border,
        rect.inflate(-2, -2)
    )

    # Внутренняя заливка
    pygame.draw.rect(
        surface,
        fill,
        rect.inflate(-5, -5)
    )

    pygame.draw.rect(
        surface,
        inner,
        rect.inflate(-9, -9)
    )

    text(
        surface,
        label,
        FONT_SMALL,
        (255, 230, 190) if hovered else (222, 199, 165),
        rect.center
    )


def draw_menu(surface):
    surface.blit(menu_image, (0, 0))

    text(
        surface,
        "Haunted Manor",
        FONT_TITLE,
        (112, 72, 48),
        (SW // 2, 75)
    )    # Обводка названия
    for dx, dy in [
        (-1, -1), (0, -1), (1, -1),
        (-1, 0),           (1, 0),
        (-1, 1),  (0, 1),  (1, 1)
    ]:
        text(
            surface,
            "Haunted Manor",
            FONT_TITLE,
            (210, 185, 145),
            (SW // 2 + dx, 75 + dy)
        )

    # Основной текст
    text(
        surface,
        "Haunted Manor",
        FONT_TITLE,
        (112, 72, 48),
        (SW // 2, 75)
    )

    draw_menu_button(surface, START_RECT, "START")
    draw_menu_button(surface, EXIT_RECT, "EXIT")

# КАРТОЧКИ ОРУЖИЯ

def draw_card_base(surface, x, y, affordable):

    color = (62, 52, 75) if affordable else (37, 34, 46)

    border = GOLD if affordable else (83, 77, 88)

    pixel_rect(surface, (18, 17, 28), x, y, 34, 32)

    pixel_rect(surface, border, x + 1, y + 1, 32, 30)

    pixel_rect(surface, color, x + 3, y + 3, 28, 26)


def draw_cannon_card(surface, x, y, affordable):

    draw_card_base(surface, x, y, affordable)

    # Маленькая пушка
    pixel_rect(surface, (82, 78, 87), x + 10, y + 10, 14, 12)

    pixel_rect(surface, (145, 145, 151), x + 12, y + 11, 10, 8)

    pixel_rect(surface, (52, 49, 58), x + 20, y + 12, 10, 5)

    pixel_rect(surface, (183, 180, 180), x + 25, y + 13, 7, 3)

    draw_coin_icon(surface, (x + 7, y + 26), 4)

    text(
        surface,
        "20",
        FONT_SMALL,
        GOLD_LIGHT if affordable else GREY,
        (x + 23, y + 26)
    )


def draw_vacuum_card(surface, x, y, affordable):

    draw_card_base(surface, x, y, affordable)

    pixel_rect(surface, (117, 81, 126), x + 8, y + 9, 19, 13)

    pixel_rect(surface, (52, 43, 66), x + 11, y + 12, 13, 8)

    pixel_rect(surface, (182, 162, 184), x + 24, y + 13, 7, 4)

    draw_coin_icon(surface, (x + 7, y + 26), 4)

    text(
        surface,
        "50",
        FONT_SMALL,
        GOLD_LIGHT if affordable else GREY,
        (x + 23, y + 26)
    )

def draw_salt_card(surface, x, y, affordable):

    draw_card_base(surface, x, y, affordable)

    # Кучка соли
    pixel_rect(surface, (245, 245, 230), x + 10, y + 9, 14, 5)
    pixel_rect(surface, (255, 255, 245), x + 13, y + 6, 7, 3)
    pixel_rect(surface, (205, 210, 205), x + 8, y + 14, 18, 3)

    # Цена
    pixel_rect(surface, (220, 185, 70), x + 5, y + 23, 5, 5)
    text(
        surface,
        "60",
        FONT_SMALL,
        GOLD_LIGHT if affordable else GREY,
        (x + 23, y + 26)
    )

def draw_garlic_card(surface, x, y, affordable):

    draw_card_base(surface, x, y, affordable)

    surface.blit(
        garlic_image,
        (x + 2, y - 1)
    )

    draw_coin_icon(surface, (x + 7, y + 26), 4)

    text(
        surface,
        "100",
        FONT_SMALL,
        GOLD_LIGHT if affordable else GREY,
        (x + 23, y + 26)
    )

def draw_souls_lantern_card(surface, x, y, affordable):

    draw_card_base(surface, x, y, affordable)

    small_lantern = pygame.transform.scale(
        souls_lantern_image,
        (26, 26)
    )

    surface.blit(
        small_lantern,
        (x + 4, y + 2)
    )

    draw_coin_icon(surface, (x + 7, y + 26), 4)

    text(
        surface,
        "120",
        FONT_SMALL,
        GOLD_LIGHT if affordable else GREY,
        (x + 23, y + 26)
    )

def draw_hud(surface, elapsed_time, killed_count, coins):
    

    pixel_rect(surface, (24, 22, 37), 0, 0, SW, HUD_HEIGHT)

    pixel_rect(surface, (104, 79, 112), 0, 42, SW, 2)

    text(
        surface,
        "ARSENAL:",
        FONT_SMALL,
        (156, 147, 166),
        (77, 10)
    )

    draw_cannon_card(
        surface, 105, 5, coins >= CANNON_COST
    )

    draw_vacuum_card(
        surface, 143, 5, coins >= VACUUM_COST
    )

    draw_salt_card(
        surface,
        181,
        5,
        coins >= SALT_COST
    )

    # Закрытые карточки будущего оружия

    draw_garlic_card(
        surface,
        219,
        5,
        coins >= GARLIC_COST
    )

    draw_souls_lantern_card(
        surface,
        256,
        5,
        coins >= SOULS_LANTERN_COST
    )

    text(
        surface,
        f"KILLED: {killed_count}",
        FONT_SMALL,
        (211, 190, 180),
        (381, 13)
    )

    text(
        surface,
        f"TIME: {int(elapsed_time)}",
        FONT_SMALL,
        (165, 156, 172),
        (381, 29)
    )

    draw_coin_icon(surface, (453, 25), 6)

    text(
        surface,
        coins,
        FONT_MEDIUM,
        GOLD_LIGHT,
        (478, 25)
    )

    # Кнопка паузы
    mouse_pos = pygame.mouse.get_pos()
    mouse_pos = (mouse_pos[0] // SCALE, mouse_pos[1] // SCALE)

    hovered = PAUSE_BUTTON_RECT.collidepoint(mouse_pos)

    pause_color = (145, 94, 55) if hovered else (105, 65, 39)

    pygame.draw.rect(
        surface,
        pause_color,
        PAUSE_BUTTON_RECT
    )

    # Две полоски символа паузы
    pixel_rect(surface, (235, 210, 170), 419, 19, 3, 10)
    pixel_rect(surface, (235, 210, 170), 424, 19, 3, 10)

def draw_pause_overlay(surface):
    # Затемнение игрового поля
    shade = pygame.Surface((SW, SH), pygame.SRCALPHA)
    shade.fill((8, 7, 15, 185))
    surface.blit(shade, (0, 0))

    # Гроб
    coffin = [
        (195, 95),
        (305, 95),
        (325, 128),
        (313, 230),
        (187, 230),
        (175, 128)
    ]

    pygame.draw.polygon(surface, (31, 23, 36), coffin)
    pygame.draw.polygon(surface, (139, 91, 87), coffin, 3)

    pygame.draw.line(
        surface, (139, 91, 87),
        (250, 112), (250, 210), 2
    )

    pygame.draw.line(
        surface, (139, 91, 87),
        (229, 140), (271, 140), 2
    )

    # Заголовок
    text(
        surface,
        "GAME PAUSED",
        FONT_BIG,
        (235, 210, 192),
        (250, 133)
    )

    # Кнопки
    draw_menu_button(surface, PAUSE_RESTART_RECT, "RESTART")
    draw_menu_button(surface, PAUSE_LEAVE_RECT, "LEAVE")

    # Красный крестик
    pygame.draw.rect(
        surface,
        (125, 30, 35),
        PAUSE_CLOSE_RECT
    )

    pygame.draw.line(
        surface,
        (255, 210, 195),
        (297, 102),
        (305, 110),
        2
    )

    pygame.draw.line(
        surface,
        (255, 210, 195),
        (305, 102),
        (297, 110),
        2
    )

def draw_game_over(
    canvas,
    elapsed_time,
    killed_count
):

    shade = pygame.Surface(
        (SW, SH),
        pygame.SRCALPHA
    )

    shade.fill((8, 7, 15, 185))
    canvas.blit(shade, (0, 0))

    coffin = [
        (195, 95),
        (305, 95),
        (325, 128),
        (313, 230),
        (187, 230),
        (175, 128)
    ]

    pygame.draw.polygon(canvas, (31, 23, 36), coffin)
    pygame.draw.polygon(canvas, (139, 91, 87), coffin, 3)

    pygame.draw.line(canvas, (139, 91, 87), (250, 112), (250, 210), 2)
    pygame.draw.line(canvas, (139, 91, 87), (229, 140), (271, 140), 2)

    text(canvas, "DEFEAT", FONT_BIG, (235, 210, 192), (250, 145))
    text(canvas, "A GHOST GOT INSIDE...", FONT_SMALL, (190, 169, 183), (250, 165))
    text(canvas, f"TIME: {int(elapsed_time)}", FONT_SMALL, (190, 169, 183), (250, 178))
    text(canvas, f"KILLED: {killed_count}", FONT_SMALL, (190, 169, 183), (250, 190))
    text(canvas, "PRESS R TO RESTART", FONT_TINY, (240, 222, 202), (250, 205))

# ОРУЖИЕ И ПЕРЕТАСКИВАНИЕ

def draw_dragging_preview(
    canvas,
    dragging,
    dragging_kind,
    elapsed_time,
    ghosts,
    cannons,
    vacuum_traps,
    salt_trails,
    garlic_bombs,
    souls_lanterns
):

    if dragging is None:
        return

    mx, my = dragging

    cell = cell_from_mouse(dragging)

    if cell is not None:

        row, col = cell

        x = cell_x(row, col)
        y = GRID_Y + row * CELL_H

        occupied = cell_is_occupied(
            row,
            col,
            cannons,
            vacuum_traps,
            salt_trails,
            garlic_bombs,
            souls_lanterns
        )

        color = (
            (92, 168, 99)
            if not occupied
            else (185, 75, 75)
        )

        pygame.draw.rect(
            canvas,
            color,
            (x, y, CELL_W, CELL_H),
            2
        )

        if not occupied:

            if dragging_kind == "cannon":
                draw_cannon(
                    canvas,
                    Cannon(row, col),
                    elapsed_time,
                    ghosts
                )

            elif dragging_kind == "vacuum":
                draw_vacuum_trap(
                    canvas,
                    VacuumTrap(row, col),
                    elapsed_time
                )

            elif dragging_kind == "salt":
                draw_salt_trail(
                    canvas,
                    SaltTrail(row, col)
                )

            elif dragging_kind == "garlic":
                canvas.blit(
                    garlic_image,
                    (
                        x + (CELL_W - garlic_image.get_width()) // 2,
                        y + (CELL_H - garlic_image.get_height()) // 2
                    )
                )

            elif dragging_kind == "lantern":
                draw_souls_lantern(
                    canvas,
                    SoulsLantern(row, col)
                )

    if dragging_kind == "cannon":
        draw_cannon_card(canvas, mx - 17, my - 16, True)

    elif dragging_kind == "vacuum":
        draw_vacuum_card(canvas, mx - 17, my - 16, True)

    elif dragging_kind == "salt":
        draw_salt_card(canvas, mx - 17, my - 16, True)

    elif dragging_kind == "garlic":
        draw_garlic_card(canvas, mx - 17, my - 16, True)

    elif dragging_kind == "lantern":
        draw_souls_lantern_card(canvas, mx - 17, my - 16, True)