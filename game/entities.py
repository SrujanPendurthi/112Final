from game.constants import TS


class Player:
    def __init__(self):
        self.x            = 60
        self.y            = 300
        self.velocityX    = 0
        self.velocityY    = 0
        self.maxVelocityX = 200
        self.maxVelocityY = 200
        self.acceleration = 400
        self.jumpSpeed    = 500
        self.jumpCounter  = 0
        self.playerSize   = 30
        self.onGround     = False
        self.movingLeft   = False
        self.movingRight  = False
        self.isGrappling  = False
        self.grappleX     = None
        self.grappleY     = None
        self.currentFrame   = 0
        self.animationSpeed = 0.1
        self.animationTimer = 0
        self.facingRight  = True
        self.lives        = 3


class Tile:
    def __init__(self, x: int, y: int, tile_type: str):
        self.x        = x
        self.y        = y
        self.tileSize = TS
        self.type     = tile_type

    def __repr__(self) -> str:
        return self.type


class Monster:
    def __init__(self, x: int, y: int):
        self.x          = x
        self.y          = y
        self.width      = 30
        self.height     = 30
        self.speed      = 80
        self.direction  = 1
        self.velocityY  = 0
        self.originX    = x          # spawn point, used for fall recovery
        self.originY    = y
        self.leftBound  = x - 60     # symmetric patrol leash (top-left x)
        self.rightBound = x + 60
