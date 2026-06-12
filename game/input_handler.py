from game.world import loadLevel


def onKeyPress(app, key: str) -> None:
    if app.gameOver:
        app.gameOver     = False
        app.player.lives = 3
        loadLevel(app, 0)
        return
    if app.startScreen:
        app.startScreen = False
        return
    if key == 'space' and app.player.jumpCounter < 2:
        app.player.onGround  = False
        app.player.velocityY = -app.player.jumpSpeed
        app.player.jumpCounter += 1

def onKeyRelease(app, key: str) -> None:
    if key == 'a':
        app.player.movingLeft  = False
    if key == 'd':
        app.player.movingRight = False

def onMousePress(app, mx: int, my: int) -> None:
    for tile in app.tiles:
        if tile.x <= mx <= tile.x + tile.tileSize and tile.y <= my <= tile.y + tile.tileSize:
            app.player.isGrappling = True
            app.player.grappleX    = mx
            app.player.grappleY    = my

def onMouseHold(app, mx: int, my: int) -> None:
    for tile in app.tiles:
        if tile.x <= mx <= tile.x + tile.tileSize and tile.y <= my <= tile.y + tile.tileSize:
            app.player.isGrappling = True
            app.player.grappleX    = mx
            app.player.grappleY    = my

def onMouseRelease(app, mx: int, my: int) -> None:
    app.player.isGrappling = False
    app.player.grappleX    = None
    app.player.grappleY    = None
