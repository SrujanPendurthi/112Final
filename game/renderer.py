import math
import pygame

from game.constants import (
    SCREEN_W, SCREEN_H, TS,
    LIGHT_BLUE, BLACK, RED, WHITE,
    GRAY, DARK_GRAY, ORANGE, GREEN, DARK_GREEN,
    TEAL, YELLOW, CRIMSON, GOLD,
)


def redrawAll(app) -> None:
    if app.startScreen:
        _drawStartScreen(app)
        return

    app.screen.fill(LIGHT_BLUE)

    for tile in app.tiles:
        _drawTile(app.screen, tile)

    _drawMonsters(app)
    _drawPlayer(app)

    if app.player.isGrappling:
        _drawGrapple(app)

    _label(app, f'Lives: {app.player.lives}',     350, 390, color=RED)
    _label(app, f'Level: {app.currentLevel + 1}',  50, 390, color=BLACK)

    if app.levelComplete:
        _drawLevelComplete(app)
    elif app.gameOver:
        _drawGameOver(app)


# ── Screen overlays ────────────────────────────────────────────────────────────

def _drawStartScreen(app) -> None:
    app.screen.fill(BLACK)
    _label(app, '112 FINAL',               SCREEN_W // 2, SCREEN_H // 2 - 50,
           font=app.title_font, color=GOLD)
    _label(app, 'PRESS ANY KEY TO START',  SCREEN_W // 2, SCREEN_H // 2,      color=WHITE)
    _label(app, 'A / D  move       SPACE  jump (x2)',
           SCREEN_W // 2, SCREEN_H // 2 + 40, color=GRAY)
    _label(app, 'CLICK a tile to grapple',
           SCREEN_W // 2, SCREEN_H // 2 + 62, color=GRAY)
    _label(app, 'Reach the  ★  to advance',
           SCREEN_W // 2, SCREEN_H // 2 + 84, color=YELLOW)

def _drawLevelComplete(app) -> None:
    _overlay(app.screen, 150)
    _label(app, f'LEVEL {app.currentLevel} COMPLETE!',
           SCREEN_W // 2, SCREEN_H // 2 - 16, font=app.title_font, color=GOLD)
    _label(app, 'Loading next level…', SCREEN_W // 2, SCREEN_H // 2 + 20, color=WHITE)

def _drawGameOver(app) -> None:
    _overlay(app.screen, 180)
    _label(app, 'GAME OVER',
           SCREEN_W // 2, SCREEN_H // 2 - 20, font=app.title_font, color=RED)
    _label(app, 'PRESS ANY KEY TO RESTART',
           SCREEN_W // 2, SCREEN_H // 2 + 20, color=WHITE)

def _overlay(screen: pygame.Surface, alpha: int) -> None:
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    surf.fill((0, 0, 0, alpha))
    screen.blit(surf, (0, 0))


# ── Shared helper ──────────────────────────────────────────────────────────────

def _label(app, text: str, cx: float, cy: float,
           font=None, color=RED) -> None:
    f    = font or app.font
    surf = f.render(text, True, color)
    app.screen.blit(surf, surf.get_rect(center=(int(cx), int(cy))))


# ── Tile drawing ───────────────────────────────────────────────────────────────

def _drawTile(screen: pygame.Surface, tile) -> None:
    r = pygame.Rect(tile.x, tile.y, tile.tileSize, tile.tileSize)
    t = str(tile)

    if t == 'block':
        pygame.draw.rect(screen, GRAY, r)
        pygame.draw.rect(screen, DARK_GRAY, r, 2)

    elif t == 'surface':
        pygame.draw.rect(screen, TEAL, r)
        pygame.draw.rect(screen, DARK_GRAY, r, 1)

    elif t == 'breakable':
        pygame.draw.rect(screen, ORANGE, r)
        pygame.draw.rect(screen, DARK_GRAY, r, 2)
        pygame.draw.line(screen, DARK_GRAY,
                         (tile.x + 5,  tile.y + 8),  (tile.x + 18, tile.y + 22), 1)
        pygame.draw.line(screen, DARK_GRAY,
                         (tile.x + 20, tile.y + 5),  (tile.x + 10, tile.y + 25), 1)

    elif t == 'spike':
        pygame.draw.rect(screen, DARK_GRAY, r)
        for i in range(3):
            bx  = tile.x + i * 10
            pts = [(bx, tile.y + TS), (bx + 5, tile.y + 4), (bx + 10, tile.y + TS)]
            pygame.draw.polygon(screen, CRIMSON, pts)

    elif t == 'goal':
        pygame.draw.rect(screen, GOLD, r)
        pygame.draw.rect(screen, ORANGE, r, 2)
        cx = tile.x + TS // 2
        cy = tile.y + TS // 2
        pts = [
            (cx + (11 if i % 2 == 0 else 5) * math.cos(math.pi / 2 + i * math.pi / 5),
             cy - (11 if i % 2 == 0 else 5) * math.sin(math.pi / 2 + i * math.pi / 5))
            for i in range(10)
        ]
        pygame.draw.polygon(screen, ORANGE, pts)


# ── Entity drawing ─────────────────────────────────────────────────────────────

def _drawPlayer(app) -> None:
    p = app.player
    x, y, s = int(p.x), int(p.y), p.playerSize
    body = pygame.Rect(x, y, s, s)
    pygame.draw.rect(app.screen, GREEN,      body, border_radius=4)
    pygame.draw.rect(app.screen, DARK_GREEN, body, 2, border_radius=4)
    eye_x = x + s - 8 if p.facingRight else x + 4
    pygame.draw.circle(app.screen, WHITE, (eye_x, y + 10), 5)
    pygame.draw.circle(app.screen, BLACK,
                       (eye_x + (2 if p.facingRight else -2), y + 10), 2)

def _drawGrapple(app) -> None:
    p   = app.player
    src = (int(p.x + p.playerSize // 2), int(p.y + p.playerSize // 2))
    dst = (int(p.grappleX), int(p.grappleY))
    pygame.draw.line(app.screen, DARK_GRAY, src, dst, 2)
    pygame.draw.circle(app.screen, RED, dst, 5)

def _drawMonsters(app) -> None:
    for m in app.monsters:
        x, y = int(m.x), int(m.y)
        body = pygame.Rect(x, y, m.width, m.height)
        pygame.draw.rect(app.screen, CRIMSON, body, border_radius=4)
        pygame.draw.rect(app.screen, BLACK,   body, 2, border_radius=4)
        ex = x + m.width - 8 if m.direction == 1 else x + 4
        pygame.draw.circle(app.screen, YELLOW, (ex, y + 10), 4)
        pygame.draw.circle(app.screen, BLACK,  (ex, y + 10), 2)
