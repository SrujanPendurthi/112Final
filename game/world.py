from game.constants import TS
from game.entities import Monster, Tile
from game.level_gen import generate_level


def createMap(app) -> None:
    tileMap = generate_level(app.currentLevel)
    for row, cells in enumerate(tileMap):
        for col, cell in enumerate(cells):
            x, y = col * TS, row * TS
            if cell == 1:
                app.tiles.append(Tile(x, y, 'block'))
            elif cell == 2:
                app.tiles.append(Tile(x, y, 'spike'))
            elif cell == 3:
                app.tiles.append(Tile(x, y, 'breakable'))
            elif cell == 4:
                app.tiles.append(Tile(x, y, 'surface'))
            elif cell == 5:
                app.monsters.append(Monster(x, y))
            elif cell == 6:
                app.tiles.append(Tile(x, y, 'goal'))


def loadLevel(app, index: int) -> None:
    app.tiles               = []
    app.monsters            = []
    app.currentLevel        = index
    app.levelComplete       = False
    app.levelCompleteTimer  = 0.0

    p = app.player
    p.x, p.y       = 60, 300
    p.velocityX     = 0
    p.velocityY     = 0
    p.isGrappling   = False
    p.grappleX      = None
    p.grappleY      = None
    p.jumpCounter   = 0

    createMap(app)


def resetLevel(app) -> None:
    loadLevel(app, app.currentLevel)
