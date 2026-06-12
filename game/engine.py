import sys
import pygame

from game.constants import SCREEN_W, SCREEN_H, FPS, FIXED_DT
from game.entities import Player
from game.world import createMap, loadLevel
from game.physics import onStep
from game.renderer import redrawAll
from game.input_handler import (
    onKeyPress, onKeyRelease,
    onMousePress, onMouseHold, onMouseRelease,
)


class Game:
    def __init__(self):
        pygame.init()
        self.screen     = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption('112 Final')
        self.clock      = pygame.time.Clock()
        self.font       = pygame.font.SysFont('Arial', 14, bold=True)
        self.title_font = pygame.font.SysFont('Arial', 26, bold=True)

        self.player             = Player()
        self.tiles              = []
        self.monsters           = []
        self.currentLevel       = 0
        self.gameOver           = False
        self.startScreen        = True
        self.levelComplete      = False
        self.levelCompleteTimer = 0.0

        createMap(self)

    def run(self) -> None:
        while True:
            self.clock.tick(FPS)
            self._handleEvents()
            self._handleHeldInputs()
            onStep(self)
            redrawAll(self)
            pygame.display.flip()

    def _handleEvents(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                onKeyPress(self, pygame.key.name(event.key))
            elif event.type == pygame.KEYUP:
                onKeyRelease(self, pygame.key.name(event.key))
            elif event.type == pygame.MOUSEBUTTONDOWN:
                onMousePress(self, *event.pos)
            elif event.type == pygame.MOUSEBUTTONUP:
                onMouseRelease(self, *event.pos)

    def _handleHeldInputs(self) -> None:
        keys = pygame.key.get_pressed()
        self.player.movingLeft  = bool(keys[pygame.K_a])
        self.player.movingRight = bool(keys[pygame.K_d])

        # Grapple force applied here so physics.py stays pure
        if self.player.isGrappling:
            p    = self.player
            dx   = p.grappleX - p.x
            dy   = p.grappleY - p.y
            dist = (dx**2 + dy**2) ** 0.5
            if dist > 5:
                f = 700 / dist
                p.velocityX += dx * f * FIXED_DT
                p.velocityY += dy * f * FIXED_DT

        if pygame.mouse.get_pressed()[0]:
            onMouseHold(self, *pygame.mouse.get_pos())
