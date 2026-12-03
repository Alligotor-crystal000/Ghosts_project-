import math
import random
import sys
import os
import pygame

pygame.init()

# ============================================================
# НАСТРОЙКИ ИГРЫ
# ============================================================

WIDTH, HEIGHT = 1000, 650

# Внутреннее разрешение для пиксельной графики
SW, SH = 500, 325

SCALE = 2
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
canvas = pygame.Surface((SW, SH))

# ФОН ГЛАВНОГО МЕНЮ
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

menu_image = pygame.image.load(
    os.path.join(BASE_DIR, "main_menu.png")
).convert()

menu_image = pygame.transform.scale(
    menu_image, (SW, SH)
)

garlic_image = pygame.image.load(
    os.path.join(BASE_DIR, "garlic_bomb.png")
).convert_alpha()
garlic_image = pygame.transform.scale(garlic_image, (30, 30))

pygame.display.set_caption("DEFEND YOUR MANOR FROM UNINVITED GUESTS")

clock = pygame.time.Clock()

# ============================================================
# ЦВЕТОВАЯ ПАЛИТРА
# ============================================================

BLACK = (20, 19, 30)
DARK = (29, 27, 42)
PURPLE = (55, 43, 67)
PURPLE_LIGHT = (94, 72, 104)

WHITE = (231, 232, 220)
GREY = (139, 143, 155)
DARK_GREY = (65, 66, 78)

GOLD = (238, 188, 86)
GOLD_LIGHT = (255, 225, 137)

GRASS_DARK = (39, 61, 42)
GRASS = (48, 77, 46)
GRASS_LIGHT = (66, 99, 54)

METAL = (130, 137, 148)
METAL_LIGHT = (181, 186, 193)

GHOST_WHITE = (231, 232, 220)

# ============================================================
# ШРИФТЫ
# ============================================================

FONT_TINY = pygame.font.SysFont("arial", 7, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 8, bold=True)
FONT_MEDIUM = pygame.font.SysFont("arial", 11, bold=True)
FONT_BIG = pygame.font.SysFont("georgia", 19, bold=True)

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

# ============================================================
# ГЛАВНОЕ МЕНЮ
# ============================================================

game_state = "menu"
game_paused = False

START_RECT = pygame.Rect(195, 218, 110, 27)
EXIT_RECT = pygame.Rect(195, 251, 110, 23)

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

    draw_menu_button(surface, START_RECT, "START")
    draw_menu_button(surface, EXIT_RECT, "EXIT")

# ============================================================
# ИГРОВОЕ ПОЛЕ
# ============================================================

HUD_HEIGHT = 44

# Кнопка паузы
PAUSE_BUTTON_RECT = pygame.Rect(414, 14, 17, 20)

# Кнопки внутри окна паузы
PAUSE_CLOSE_RECT = pygame.Rect(294, 99, 14, 14)
PAUSE_RESTART_RECT = pygame.Rect(211, 157, 78, 17)
PAUSE_LEAVE_RECT = pygame.Rect(211, 178, 78, 17)

GRID_X = 93
GRID_Y = 53

GRID_COLS = 8
GRID_ROWS = 5

CELL_W = 47
CELL_H = 46

ROW_SKEW = 3

GROUND_Y = 290
MANOR_LIMIT = 87

LANE_CENTERS = [
    GRID_Y + row * CELL_H + CELL_H // 2
    for row in range(GRID_ROWS)
]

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


def cell_is_occupied(row, col, cannons, traps, salt_trails, garlic_bombs):
    return (
        any(c.row == row and c.col == col for c in cannons)
        or
        any(t.row == row and t.col == col for t in traps)
        or
        any(s.row == row and s.col == col for s in salt_trails)
        or
        any(g.row == row and g.col == col for g in garlic_bombs)
    )


# ============================================================
# ЭКОНОМИКА И ХАРАКТЕРИСТИКИ
# ============================================================

CANNON_COST = 20
VACUUM_COST = 50
SALT_COST = 60
GARLIC_COST = 150

START_COINS = 50

GHOST_HEALTH = 5
CONE_HEALTH = 10
KNIGHT_HEALTH = 15

VACUUM_COOLDOWN = 30.0


# ============================================================
# ФОН
# ============================================================

def draw_background(surface, elapsed_time):

    surface.fill((52, 28, 2))

# ============================================================
# ПОМЕСТЬЕ
# ============================================================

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


# ============================================================
# ИГРОВОЕ ПОЛЕ
# ============================================================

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


# ============================================================
# КАРТОЧКИ ОРУЖИЯ
# ============================================================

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

    color = (90, 90, 85)

    pixel_rect(surface, (48, 38, 30), x, y, 34, 32)
    pixel_rect(surface, color, x + 5, y + 5, 24, 15)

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
        "150",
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

    for i in range(2):
        x = 256 + i * 37

        pixel_rect(surface, (22, 20, 32), x, 5, 34, 32)
        pixel_rect(surface, (78, 68, 89), x + 2, 7, 30, 28)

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


# ============================================================
# МОНЕТКИ
# ============================================================

def draw_coin_icon(surface, center, radius=6):

    x, y = center

    pixel_rect(
        surface,
        (116, 76, 30),
        x - radius, y - radius,
        radius * 2, radius * 2
    )

    pixel_rect(
        surface,
        (216, 160, 48),
        x - radius + 1, y - radius + 1,
        radius * 2 - 2, radius * 2 - 2
    )

    pixel_rect(
        surface,
        (255, 222, 107),
        x - 1, y - radius + 2,
        3, radius * 2 - 4
    )


# ============================================================
# ПРИЗРАКИ
# ============================================================

def ghost_visual_y(ghost, elapsed_time):

    return int(
        ghost.y + math.sin(
            elapsed_time * 2.7 + ghost.phase
        ) * 3
    )


class Ghost:

    def __init__(self, elapsed_time):

        self.lane = random.randrange(GRID_ROWS)

        self.x = SW + random.randint(12, 50)

        self.y = (
            LANE_CENTERS[self.lane]
            + random.randint(-3, 3)
        )

        self.size = random.randint(17, 21)

        difficulty = min(
            1.8,
            1.0 + elapsed_time * 0.0035
        )

        self.speed = random.uniform(12, 17) * difficulty

        self.phase = random.uniform(0, math.tau)

        roll = random.random()

        if elapsed_time >= 100 and roll < 0.15:
            self.kind = "attacker"
            self.health = 20

        elif elapsed_time >= 65 and roll < 0.18:
            self.kind = "knight"
            self.health = KNIGHT_HEALTH

        elif elapsed_time >= 35 and roll < 0.43:
            self.kind = "cone"
            self.health = CONE_HEALTH

        else:
            self.kind = "normal"
            self.health = GHOST_HEALTH
        self.hit_flash = 0.0

        self.attack_timer = 1.0
        self.attack_interval = 1.0
        self.salt_target = None
        
        self.projectiles = []

        self.dying = False
        self.death_timer = 0.0
        self.death_duration = 0.7

    def update(self, dt):

        if self.dying:
            self.death_timer += dt
            return

        if self.salt_target is None:
            self.x -= self.speed * dt

        self.hit_flash = max(
            0,
            self.hit_flash - dt
        )

def get_salt_blocking_ghost(ghost, salt_trails):

    for salt in salt_trails:

        if salt.row != ghost.lane:
            continue

        if salt.x < ghost.x and ghost.x - salt.x <= CELL_W:
            return salt

    return None

def update_ghost_attack(ghost, cannons, vacuum_traps, salt_trails, dt):

    if ghost.dying:
        return

    if ghost.kind != "attacker" and ghost.salt_target is None:
        return

    ghost.attack_timer -= dt

    if ghost.attack_timer <= 0:

        if ghost.salt_target is not None and ghost.kind != "attacker":

            ghost.salt_target.health -= 1

            ghost.attack_timer = ghost.attack_interval
            return

        targets = [
            obj for obj in cannons + vacuum_traps + salt_trails
            if obj.row == ghost.lane
            and obj.x < ghost.x
        ]

        if targets:

            target = max(
                targets,
                key=lambda obj: obj.x
            )

            mouth_x = ghost.x
            mouth_y = ghost_visual_y(ghost, 0) + 9

            ghost.projectiles.append(
                GhostProjectile(
                    mouth_x,
                    mouth_y,
                    target
                )
            )

        ghost.attack_timer = ghost.attack_interval

def draw_ghost(surface, ghost, elapsed_time):

    x = int(ghost.x)
    y = ghost_visual_y(ghost, elapsed_time)

    progress = (
        min(1.0, ghost.death_timer / ghost.death_duration)
        if ghost.dying else 0
    )

    scale = 1.0 - progress * 0.48

    w = max(2, int(22 * scale))
    h = max(2, int(29 * scale))

    alpha_color = (
        (255, 105, 105)
        if ghost.hit_flash > 0 and not ghost.dying
        else GHOST_WHITE
    )

    # Тень
    pixel_rect(
        surface,
        (29, 39, 31),
        x - w // 2,
        y + h // 2 - 2,
        w + 5,
        3
    )

    # Основное тело
    pixel_rect(
        surface,
        (157, 165, 181),
        x - w // 2 - 1,
        y - h // 2 + 2,
        w + 2,
        h - 2
    )

    pixel_rect(
        surface,
        alpha_color,
        x - w // 2 + 2,
        y - h // 2,
        w - 4,
        h - 5
    )

    # Фиолетовая магическая обводка атакующего призрака
    if ghost.kind == "attacker" and not ghost.dying:

        purple = (164, 83, 220)

        pixel_rect(
            surface,
            purple,
            x - w // 2 - 2,
            y - h // 2,
            2,
            h - 5
        )

        pixel_rect(
            surface,
            purple,
            x + w // 2,
            y - h // 2,
            2,
            h - 5
        )

        pixel_rect(
            surface,
            purple,
            x - w // 2 + 2,
            y - h // 2 - 2,
            w - 4,
            2
        )

    # Нижние складки
    for offset in (-w // 3, 0, w // 3):
        pixel_rect(
            surface,
            alpha_color,
            x + offset - 3,
            y + h // 2 - 6,
            6,
            5
        )

    # Глаза
    pixel_rect(
        surface,
        (20, 19, 31),
        x - 6, y - 4, 3, 7
    )

    pixel_rect(
        surface,
        (20, 19, 31),
        x + 3, y - 4, 3, 7
    )

    # Рот
    pixel_rect(
        surface,
        (20, 19, 31),
        x - 3, y + 6, 6, 6
    )

    # Призрак с дорожным конусом
    if ghost.kind == "cone":

        pixel_rect(
            surface,
            (186, 80, 37),
            x - 10, y - h // 2 - 3,
            20, 5
        )

        pixel_rect(
            surface,
            (235, 117, 47),
            x - 7, y - h // 2 - 12,
            14, 10
        )

        pixel_rect(
            surface,
            (250, 226, 194),
            x - 5, y - h // 2 - 7,
            10, 2
        )

    # Рыцарь
    elif ghost.kind == "knight":

        hy = y - h // 2

        # Верх шлема
        pixel_rect(
            surface,
            (83, 91, 109),
            x - 13, hy - 5, 26, 12
        )

        pixel_rect(
            surface,
            (177, 183, 193),
            x - 10, hy - 8, 20, 9
        )

        # Закрытая лицевая часть
        pixel_rect(
            surface,
            (113, 123, 141),
            x - 11, hy + 5, 22, 17
        )

        pixel_rect(
            surface,
            (195, 199, 207),
            x - 10, hy + 5, 20, 3
        )

        # Прорезь
        pixel_rect(
            surface,
            (27, 28, 40),
            x - 7, hy + 11, 14, 3
        )

        # Металлическая полоса
        pixel_rect(
            surface,
            (205, 209, 215),
            x - 1, hy - 5, 3, 27
        )

        # Боковые пластины
        pixel_rect(
            surface,
            (91, 99, 117),
            x - 13, hy + 9, 3, 9
        )

        pixel_rect(
            surface,
            (91, 99, 117),
            x + 10, hy + 9, 3, 9
        )

    # Исчезновение
    if ghost.dying:
        pixel_rect(
            surface,
            (110, 113, 137),
            x - 5, y - 2, 3, 3
        )


# ============================================================
# ПУШКИ
# ============================================================

class Cannon:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2

        self.y = LANE_CENTERS[row]

        self.cooldown = 0.1

        self.health = 5
        self.max_health = 5

def draw_cannon(surface, cannon, elapsed_time, ghosts):

    targets = [
        g for g in ghosts
        if not g.dying
        and g.lane == cannon.row
        and g.x > cannon.x
    ]

    target = min(
        targets,
        key=lambda g: g.x
    ) if targets else None

    angle = (
        math.atan2(
            ghost_visual_y(target, elapsed_time) - cannon.y,
            target.x - cannon.x
        )
        if target else 0
    )

    x = cannon.x
    y = cannon.y

    # Тень
    pixel_rect(
        surface,
        (28, 39, 29),
        x - 13, y + 9, 28, 5
    )

    # Основание
    pixel_rect(
        surface,
        (65, 59, 62),
        x - 12, y + 3, 24, 9
    )

    pixel_rect(
        surface,
        (111, 99, 82),
        x - 9, y, 18, 5
    )

    # Корпус
    pixel_rect(
        surface,
        (80, 79, 90),
        x - 9, y - 13, 18, 16
    )

    pixel_rect(
        surface,
        (145, 145, 153),
        x - 6, y - 11, 12, 11
    )

    # Ствол
    bx = x + math.cos(angle) * 16
    by = y - 7 + math.sin(angle) * 16

    pygame.draw.line(
        surface,
        (47, 45, 55),
        (x, y - 7),
        (int(bx), int(by)),
        7
    )

    pygame.draw.line(
        surface,
        (172, 171, 175),
        (x, y - 7),
        (int(bx), int(by)),
        3
    )

    pixel_rect(
        surface,
        (62, 58, 69),
        int(bx) - 3,
        int(by) - 2,
        7, 5
    )


# ============================================================
# ПЫЛЕСОСЫ-ЛОВУШКИ
# ============================================================

class VacuumTrap:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2

        self.y = LANE_CENTERS[row]

        self.cooldown = 0.0
        self.max_cooldown = VACUUM_COOLDOWN

        self.health = 5
        self.max_health = 5

    def update(self, dt):

        self.cooldown = max(
            0,
            self.cooldown - dt
        )

# ============================================================
# ДОРОЖКА ИЗ СОЛИ
# ============================================================

class SaltTrail:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2
        self.y = LANE_CENTERS[row]

        self.health = 50
        self.max_health = 50

        self.attack_timer = 0.0
        self.attack_interval = 1.0

def draw_salt_trail(surface, salt):

    x = salt.x
    y = salt.y

    # Тень на земле
    pixel_rect(
        surface,
        (31, 43, 31),
        x - 18, y + 9, 36, 4
    )

    # Основа дорожки
    pixel_rect(
        surface,
        (135, 137, 132),
        x - 17, y + 2, 34, 9
    )

    # Белая соль
    pixel_rect(
        surface,
        (225, 226, 218),
        x - 15, y + 3, 30, 6
    )

    # Светлые кристаллы
    pixel_rect(
        surface,
        (255, 255, 242),
        x - 11, y + 1, 5, 3
    )

    pixel_rect(
        surface,
        (255, 255, 242),
        x + 3, y, 6, 4
    )

    pixel_rect(
        surface,
        (190, 196, 190),
        x + 10, y + 5, 4, 2
    )

def draw_vacuum_trap(surface, trap, elapsed_time):

    ready = trap.cooldown <= 0

    body = (
        (111, 77, 126)
        if ready else (104, 49, 57)
    )

    indicator = (
        (95, 230, 130)
        if ready else (237, 65, 65)
    )

    x = trap.x
    y = trap.y

    # Тень
    pixel_rect(
        surface,
        (27, 37, 30),
        x - 14, y + 11, 29, 4
    )

    # Основание
    pixel_rect(
        surface,
        (68, 57, 77),
        x - 12, y + 5, 24, 7
    )

    # Корпус
    pixel_rect(
        surface,
        body,
        x - 11, y - 10, 22, 17
    )

    pixel_rect(
        surface,
        (180, 157, 183),
        x - 9, y - 8, 18, 3
    )

    # Отверстие
    pixel_rect(
        surface,
        (28, 24, 36),
        x - 7, y - 5, 14, 12
    )

    # Лопасти
    rotation = elapsed_time * 5 if ready else elapsed_time * 1.5

    for i in range(4):

        angle = rotation + i * math.pi / 2

        ex = x + math.cos(angle) * 6
        ey = y + math.sin(angle) * 4

        pygame.draw.line(
            surface,
            (185, 169, 192),
            (x, y),
            (int(ex), int(ey)),
            2
        )

    # Индикатор
    pixel_rect(
        surface,
        (29, 24, 34),
        x - 3, y - 15, 7, 5
    )

    pixel_rect(
        surface,
        indicator,
        x - 1, y - 14, 3, 3
    )

    # Перезарядка
    if not ready:

        text(
            surface,
            math.ceil(trap.cooldown),
            FONT_SMALL,
            (255, 160, 160),
            (x, y + 21)
        )

# ============================================================
# ЧЕСНОЧНАЯ БОМБА
# ============================================================

class GarlicBomb:

    def __init__(self, row, col):
        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2
        self.y = LANE_CENTERS[row]

        self.timer = 1.0
        self.red_timer = 0.2

        self.exploded = False

# ============================================================
# СНАРЯДЫ
# ============================================================

class Bullet:

    def __init__(self, x, y, target):

        self.x = x
        self.y = y

        self.target = target

        self.speed = 230
        self.radius = 3


def draw_bullet(surface, bullet):

    x = int(bullet.x)
    y = int(bullet.y)

    pixel_rect(
        surface,
        (43, 41, 50),
        x - 4, y - 3, 9, 7
    )

    pixel_rect(
        surface,
        (159, 165, 178),
        x - 3, y - 2, 7, 5
    )

    pixel_rect(
        surface,
        (222, 224, 229),
        x - 2, y - 2, 3, 2
    )

class GhostProjectile:

    def __init__(self, x, y, target):

        self.x = x
        self.y = y

        self.target = target

        self.speed = 110
        self.radius = 3

        self.active = True

def draw_ghost_projectile(surface, projectile):

    x = int(projectile.x)
    y = int(projectile.y)

    pixel_rect(
        surface,
        (45, 24, 43),
        x - 4, y - 4, 9, 9
    )

    pixel_rect(
        surface,
        (183, 75, 105),
        x - 3, y - 3, 7, 7
    )

    pixel_rect(
        surface,
        (255, 177, 184),
        x - 1, y - 1, 3, 3
    )

# ============================================================
# ВСПЛЫВАЮЩИЕ МОНЕТЫ
# ============================================================

class CoinPopup:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.timer = 0
        self.duration = 0.9


def draw_coin_popup(surface, popup):

    if popup.timer >= popup.duration:
        return

    draw_coin_icon(
        surface,
        (int(popup.x), int(popup.y)),
        4
    )

    text(
        surface,
        "+10",
        FONT_SMALL,
        GOLD_LIGHT,
        (int(popup.x) + 12, int(popup.y))
    )


# ============================================================
# ЭФФЕКТЫ
# ============================================================

class Spark:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        angle = random.uniform(0, math.tau)
        speed = random.uniform(12, 50)

        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 8

        self.life = random.uniform(0.25, 0.55)
        self.max_life = self.life

        self.radius = random.randint(1, 2)

class GarlicSmoke:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.vx = random.uniform(-18, 18)
        self.vy = random.uniform(-28, -8)

        self.life = random.uniform(0.5, 0.9)
        self.max_life = self.life

        self.radius = random.randint(3, 6)

        self.color = random.choice([
            (100, 170, 80),
            (130, 190, 90),
            (75, 145, 65),
            (160, 190, 100)
        ])

def draw_spark(surface, spark):

    if spark.life <= 0:
        return

    color = (
        (255, 211, 126)
        if spark.life > spark.max_life * 0.5
        else (193, 139, 91)
    )

    pixel_rect(
        surface,
        color,
        int(spark.x),
        int(spark.y),
        spark.radius + 1,
        spark.radius + 1
    )

def draw_garlic_smoke(surface, smoke):

    if smoke.life <= 0:
        return

    fade = smoke.life / smoke.max_life

    radius = max(1, int(smoke.radius * fade))

    pygame.draw.circle(
        surface,
        smoke.color,
        (int(smoke.x), int(smoke.y)),
        radius
    )

# ============================================================
# УНИЧТОЖЕНИЕ ПРИЗРАКА
# ============================================================

def destroy_ghost(ghost, coins, coin_popups, sparks, killed_count):

    if ghost.dying:
        return coins, killed_count

    ghost.dying = True
    ghost.death_timer = 0

    coins += 10
    killed_count += 1

    coin_popups.append(
        CoinPopup(ghost.x, ghost.y)
    )

    for _ in range(18):
        sparks.append(
            Spark(ghost.x, ghost.y)
        )

    return coins, killed_count

# ============================================================
# СБРОС ИГРЫ
# ============================================================

def reset_game():

    return (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        0.0,
        0.0,
        0,
        0,
        START_COINS,
        False,
        None,
        None
    )


(
    ghosts,
    cannons,
    vacuum_traps,
    salt_trails,
    garlic_bombs,
    bullets,
    sparks,
    coin_popups,
    elapsed_time,
    spawn_timer,
    escaped_count,
    killed_count,
    coins,
    game_over,
    dragging,
    dragging_kind
) = reset_game()


# ============================================================
# ОТРИСОВКА ПЕРСОНАЖЕЙ
# ============================================================

def draw_world_objects(surface, ghosts, cannons, traps, salt_trails, garlic_bombs, elapsed_time):

    objects = []

    for bomb in garlic_bombs:
        objects.append((bomb.y, "garlic", bomb))

    for cannon in cannons:
        objects.append((cannon.y, "cannon", cannon))

    for trap in traps:
        objects.append((trap.y, "trap", trap))

    for salt in salt_trails:
        objects.append((salt.y + 10, "salt", salt))

    for ghost in ghosts:
        objects.append((
            ghost_visual_y(ghost, elapsed_time),
            "ghost",
            ghost
        ))

    objects.sort(key=lambda item: item[0])

    for _, kind, obj in objects:

        if kind == "cannon":
            draw_cannon(
                surface,
                obj,
                elapsed_time,
                ghosts
            )

        elif kind == "trap":
            draw_vacuum_trap(
                surface,
                obj,
                elapsed_time
            )

        elif kind == "salt":
            draw_salt_trail(
                surface,
                obj
            )

        elif kind == "garlic":

            image = garlic_image

            if obj.timer <= obj.red_timer:
                image = garlic_image.copy()
                image.fill(
                    (255, 70, 70, 255),
                    special_flags=pygame.BLEND_RGBA_MULT
                )

            surface.blit(
                image,
                (
                    int(obj.x - image.get_width() // 2),
                    int(obj.y - image.get_height() // 2)
                )
            )

        elif kind == "ghost":
            draw_ghost(
                surface,
                obj,
                elapsed_time
            )

            if not obj.dying:

                for projectile in obj.projectiles:
                    draw_ghost_projectile(
                        surface,
                        projectile
                    )

# ============================================================
# ГЛАВНЫЙ ЦИКЛ
# ============================================================

running = True

while running:

    dt = min(clock.tick(FPS) / 1000.0, 0.05)

    # --------------------------------------------------------
    # СОБЫТИЯ
    # --------------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if game_state == "menu":

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                mouse_pos = (
                    event.pos[0] // SCALE,
                    event.pos[1] // SCALE
                )

                if START_RECT.collidepoint(mouse_pos):

                    (
                        ghosts,
                        cannons,
                        vacuum_traps,
                        salt_trails,
                        garlic_bombs,
                        bullets,
                        sparks,
                        coin_popups,
                        elapsed_time,
                        spawn_timer,
                        escaped_count,
                        killed_count,
                        coins,
                        game_over,
                        dragging,
                        dragging_kind
                    ) = reset_game()

                    game_state = "game"

                elif EXIT_RECT.collidepoint(mouse_pos):
                    running = False

            continue

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_r and game_over:

                (
                    ghosts,
                    cannons,
                    vacuum_traps,
                    salt_trails,
                    garlic_bombs,
                    bullets,
                    sparks,
                    coin_popups,
                    elapsed_time,
                    spawn_timer,
                    escaped_count,
                    killed_count,
                    coins,
                    game_over,
                    dragging,
                    dragging_kind
                ) = reset_game()

        if not game_over:

            mouse_pos = (
                event.pos[0] // SCALE,
                event.pos[1] // SCALE
            ) if hasattr(event, "pos") else None

            # Обработка кнопки паузы
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and game_state == "game"
            ):

                if game_paused:

                    if PAUSE_CLOSE_RECT.collidepoint(mouse_pos):
                        game_paused = False

                    elif PAUSE_RESTART_RECT.collidepoint(mouse_pos):

                        (
                            ghosts,
                            cannons,
                            vacuum_traps,
                            salt_trails,
                            garlic_bombs,
                            bullets,
                            sparks,
                            coin_popups,
                            elapsed_time,
                            spawn_timer,
                            escaped_count,
                            killed_count,
                            coins,
                            game_over,
                            dragging,
                            dragging_kind
                        ) = reset_game()

                        game_paused = False

                    elif PAUSE_LEAVE_RECT.collidepoint(mouse_pos):
                        game_state = "menu"
                        game_paused = False


                    continue

                elif PAUSE_BUTTON_RECT.collidepoint(mouse_pos):
                    game_paused = True
                    dragging = None
                    dragging_kind = None
                    continue

            # Начало перетаскивания
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                if (
                    pygame.Rect(105, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= CANNON_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "cannon"

                elif (
                    pygame.Rect(143, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= VACUUM_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "vacuum"

                elif (
                    pygame.Rect(181, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= SALT_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "salt"

                elif (
                    pygame.Rect(219, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= GARLIC_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "garlic"
                

            # Движение карточки
            elif (
                event.type == pygame.MOUSEMOTION
                and dragging is not None
            ):

                dragging = mouse_pos

            # Установка оружия
            elif (
                event.type == pygame.MOUSEBUTTONUP
                and event.button == 1
                and dragging is not None
            ):

                cell = cell_from_mouse(mouse_pos)

                if cell is not None:

                    row, col = cell

                    occupied = cell_is_occupied(
                        row,
                        col,
                        cannons,
                        vacuum_traps,
                        salt_trails,
                        garlic_bombs,
                    )

                    if not occupied:

                        if (
                            dragging_kind == "cannon"
                            and coins >= CANNON_COST
                        ):

                            cannons.append(
                                Cannon(row, col)
                            )

                            coins -= CANNON_COST

                        elif (
                            dragging_kind == "vacuum"
                            and coins >= VACUUM_COST
                        ):

                            vacuum_traps.append(
                                VacuumTrap(row, col)
                            )

                            coins -= VACUUM_COST

                        elif (
                            dragging_kind == "salt"
                            and coins >= SALT_COST
                        ):

                            salt_trails.append(
                                SaltTrail(row, col)
                            )

                            coins -= SALT_COST

                        elif (
                            dragging_kind == "garlic"
                            and coins >= GARLIC_COST
                        ):

                            garlic_bombs.append(
                                GarlicBomb(row, col)
                            )

                            coins -= GARLIC_COST

                dragging = None
                dragging_kind = None

    # --------------------------------------------------------
    # ИГРОВАЯ ЛОГИКА
    # --------------------------------------------------------

    if game_state == "game" and not game_over and not game_paused:

        elapsed_time += dt
        spawn_timer += dt

# Механика взрыва чеснока

        for bomb in garlic_bombs[:]:

            bomb.timer -= dt

            if bomb.timer <= 0:

                for ghost in ghosts:

                    if ghost.dying:
                        continue

                    ghost_col = int(
                        (ghost.x - GRID_X - ghost.lane * ROW_SKEW)
                        // CELL_W
                    )

                    hit = (
                        (
                            ghost.lane == bomb.row
                            and ghost_col == bomb.col
                        )
                        or
                        (
                            ghost_col == bomb.col
                            and abs(ghost.lane - bomb.row) == 1
                        )
                        or
                        (
                            ghost.lane == bomb.row
                            and abs(ghost_col - bomb.col) == 1
                        )
                    )

                    if hit:

                        coins, killed_count = destroy_ghost(
                            ghost,
                            coins,
                            coin_popups,
                            sparks,
                            killed_count
                        )

                for _ in range(30):

                    sparks.append(
                        GarlicSmoke(
                            bomb.x + random.randint(-12, 12),
                            bomb.y + random.randint(-12, 12)
                        )
                    )
                garlic_bombs.remove(bomb)

        # Частота появления призраков
        spawn_interval = max(
            0.85,
            2.8 - elapsed_time * 0.014
        )

        if spawn_timer >= spawn_interval:

            ghosts.append(
                Ghost(elapsed_time)
            )

            spawn_timer = 0

        # Движение призраков и их атака
        for ghost in ghosts:
            ghost.salt_target = get_salt_blocking_ghost(ghost, salt_trails)
            ghost.update(dt)

            update_ghost_attack(
                ghost,
                cannons,
                vacuum_traps,
                salt_trails,
                dt
            )

        salt_trails[:] = [
            salt for salt in salt_trails
            if salt.health > 0
        ]

        # Удаление исчезнувших
        ghosts[:] = [
            g for g in ghosts
            if not g.dying or g.death_timer < g.death_duration
        ]

        # ----------------------------------------------------
        # ПЫЛЕСОСЫ
        # ----------------------------------------------------

        for trap in vacuum_traps:

            trap.update(dt)

            if trap.cooldown <= 0:

                for ghost in ghosts:

                    if (
                        not ghost.dying
                        and ghost.lane == trap.row
                        and trap.x - 22 < ghost.x <= trap.x + 11
                    ):

                        coins, killed_count = destroy_ghost(
                            ghost,
                            coins,
                            coin_popups,
                            sparks,
                            killed_count
                        )

                        trap.cooldown = trap.max_cooldown

                        break

        # ----------------------------------------------------
        # ПУШКИ
        # ----------------------------------------------------

        for cannon in cannons:

            cannon.cooldown = max(
                0,
                cannon.cooldown - dt
            )

            targets = [
                g for g in ghosts
                if not g.dying
                and g.lane == cannon.row
                and g.x > cannon.x
            ]

            if targets and cannon.cooldown <= 0:

                target = min(
                    targets,
                    key=lambda g: g.x
                )

                bullets.append(
                    Bullet(
                        cannon.x + 12,
                        cannon.y - 7,
                        target
                    )
                )

                cannon.cooldown = 1.15

        # ----------------------------------------------------
        # СНАРЯДЫ
        # ----------------------------------------------------

        for bullet in bullets[:]:

            if bullet.target.dying:

                bullets.remove(bullet)
                continue

            bullet.x += bullet.speed * dt

            target_y = ghost_visual_y(
                bullet.target,
                elapsed_time
            )

            if (
                abs(bullet.x - bullet.target.x)
                < bullet.target.size * 0.55 + bullet.radius

                and

                abs(bullet.y - target_y)
                < bullet.target.size * 0.65 + bullet.radius
            ):

                target = bullet.target

                target.health -= 1
                target.hit_flash = 0.5

                bullets.remove(bullet)

                for _ in range(5):

                    sparks.append(
                        Spark(target.x, target_y)
                    )

                if target.health <= 0:

                    coins, killed_count = destroy_ghost(
                        target,
                        coins,
                        coin_popups,
                        sparks,
                        killed_count
                    )

            elif bullet.x > SW + 20:

                bullets.remove(bullet)
        # Снаряды атакующих призраков
        for ghost in ghosts:

            for projectile in ghost.projectiles[:]:

                if ghost.dying:
                    ghost.projectiles.clear()
                    break

                target = projectile.target

                if (
                    target not in cannons
                    and target not in vacuum_traps
                    and target not in salt_trails
                    and target not in garlic_bombs
                ):
                    ghost.projectiles.remove(projectile)
                    continue

                dx = target.x - projectile.x
                dy = target.y - projectile.y

                distance = math.hypot(dx, dy)

                if distance > 0:

                    step = min(
                        projectile.speed * dt,
                        distance
                    )

                    projectile.x += dx / distance * step
                    projectile.y += dy / distance * step

                if distance <= projectile.speed * dt + projectile.radius:

                    target.health -= 1

                    ghost.projectiles.remove(projectile)

                if target.health <= 0:

                    if target in cannons:
                        cannons.remove(target)

                    elif target in vacuum_traps:
                        vacuum_traps.remove(target)

                    elif target in salt_trails:
                        salt_trails.remove(target)

        # ----------------------------------------------------
        # МОНЕТКИ
        # ----------------------------------------------------

        for popup in coin_popups:

            popup.timer += dt
            popup.y -= 16 * dt

        coin_popups[:] = [
            p for p in coin_popups
            if p.timer < p.duration
        ]

        # ----------------------------------------------------
        # ЭФЕКТЫЫЫ
        # ----------------------------------------------------

        for spark in sparks:

            spark.life -= dt

            spark.x += spark.vx * dt
            spark.y += spark.vy * dt

            spark.vy += 40 * dt

        sparks[:] = [
            s for s in sparks
            if s.life > 0
        ]

        # ----------------------------------------------------
        # ПРОИГРЫШ
        # ----------------------------------------------------

        for ghost in ghosts:

            if (
                not ghost.dying
                and ghost.x - ghost.size * 0.55 <= MANOR_LIMIT
            ):

                escaped_count += 1
                game_over = True

                break


    # ========================================================
    # ОТРИСОВКА
    # ========================================================

    draw_background(canvas, elapsed_time)

    draw_manor(canvas)

    draw_grid(
        canvas,
        dragging is not None
    )

    # Оружие и призраки с учётом глубины
    draw_world_objects(
        canvas,
        ghosts,
        cannons,
        vacuum_traps,
        salt_trails,
        garlic_bombs,
        elapsed_time
    )

    # Снаряды
    for bullet in bullets:
        draw_bullet(canvas, bullet)

    # Частицы
    for spark in sparks:

        if isinstance(spark, GarlicSmoke):
            draw_garlic_smoke(canvas, spark)

        else:
            draw_spark(canvas, spark)

    # Всплывающие монеты
    for popup in coin_popups:
        draw_coin_popup(canvas, popup)

    # Интерфейс
    draw_hud(
        canvas,
        elapsed_time,
        killed_count,
        coins
    )

    # --------------------------------------------------------
    # ПЕРЕТАСКИВАНИЕ
    # --------------------------------------------------------

    if dragging is not None:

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

        # Карточка следует за мышью
        if dragging_kind == "cannon":

            draw_cannon_card(
                canvas,
                mx - 17,
                my - 16,
                True
            )

        elif dragging_kind == "vacuum":

            draw_vacuum_card(
                canvas,
                mx - 17,
                my - 16,
                True
            )

        elif dragging_kind == "salt":

            draw_salt_card(
                canvas,
                mx - 17,
                my - 16,
                True
            )

        elif dragging_kind == "garlic":

            draw_garlic_card(
                canvas,
                mx - 17,
                my - 16,
                True
            )

    # Подпись
    text(
        canvas,
        "DEFEND YOUR MANOR FROM UNINVITED GUESTS...",
        FONT_TINY,
        (171, 159, 165),
        (285, 318)
    )

    # ========================================================
    # ЭКРАН ПАУЗЫ
    # ========================================================

    if game_paused and game_state == "game":
        draw_pause_overlay(canvas)

    # ========================================================
    # ЭКРАН ПРОИГРЫША
    # ========================================================

    if game_over:

        shade = pygame.Surface(
            (SW, SH),
            pygame.SRCALPHA
        )

        shade.fill((8, 7, 15, 185))

        canvas.blit(shade, (0, 0))

        # Гроб
        coffin = [
            (195, 95),
            (305, 95),
            (325, 128),
            (313, 230),
            (187, 230),
            (175, 128)
        ]

        pygame.draw.polygon(
            canvas,
            (31, 23, 36),
            coffin
        )

        pygame.draw.polygon(
            canvas,
            (139, 91, 87),
            coffin,
            3
        )

        pygame.draw.line(
            canvas,
            (139, 91, 87),
            (250, 112),
            (250, 210),
            2
        )

        pygame.draw.line(
            canvas,
            (139, 91, 87),
            (229, 140),
            (271, 140),
            2
        )

        text(
            canvas,
            "DEFEAT",
            FONT_BIG,
            (235, 210, 192),
            (250, 145)
        )

        text(
            canvas,
            "A GHOST GOT INSIDE...",
            FONT_SMALL,
            (190, 169, 183),
            (250, 165)
        )

        text(
            canvas,
            f"TIME: {int(elapsed_time)}",
            FONT_SMALL,
            (190, 169, 183),
            (250, 178)
        )

        text(
            canvas,
            f"KILLED: {killed_count}",
            FONT_SMALL,
            (190, 169, 183),
            (250, 190)
        )

        text(
            canvas,
            "PRESS R TO RESTART",
            FONT_TINY,
            (240, 222, 202),
            (250, 205)
        )

    # ========================================================
    # ГЛАВНОЕ МЕНЮ
    # ========================================================

    if game_state == "menu":
        draw_menu(canvas)

    # ========================================================
    # ЭКРАН
    # ========================================================

    pygame.transform.scale(
        canvas,
        (WIDTH, HEIGHT),
        screen
    )

    pygame.display.flip()


pygame.quit()
sys.exit()