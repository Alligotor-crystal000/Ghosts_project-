import math
import random
import pygame

from game.settings import GOLD_LIGHT
from game.drawing import pixel_rect, text, FONT_SMALL

# МОНЕТКИ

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

# ВСПЛЫВАЮЩИЕ МОНЕТЫ ПРИ ПОЛУЧЕНИИ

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

def update_effects(dt, coin_popups, sparks):

    for popup in coin_popups:
        popup.timer += dt
        popup.y -= 16 * dt

    coin_popups[:] = [
        p for p in coin_popups
        if p.timer < p.duration
    ]

    for spark in sparks:
        spark.life -= dt

        spark.x += spark.vx * dt
        spark.y += spark.vy * dt

        spark.vy += 40 * dt

    sparks[:] = [
        s for s in sparks
        if s.life > 0
    ]