from game.constants import FIXED_DT, SCREEN_W, SCREEN_H, TS
from game.world import loadLevel, resetLevel

MONSTER_GRAVITY  = 500
MONSTER_MAX_FALL = 600          # terminal velocity → no tunnelling
SOLID_TYPES      = ('block', 'surface', 'breakable')

# Note: grapple force is applied in engine._handleHeldInputs before onStep is called.


def onStep(app) -> None:
    if app.gameOver or app.startScreen:
        return

    # Pause on level-complete banner, then load next level
    if app.levelComplete:
        app.levelCompleteTimer -= FIXED_DT
        if app.levelCompleteTimer <= 0:
            app.levelComplete = False
            loadLevel(app, app.currentLevel + 1)
        return

    if app.player.lives == 0:
        app.gameOver = True
        return

    p = app.player
    p.onGround = False

    _applyMovement(p)
    _capVelocity(p)

    p.x += p.velocityX * FIXED_DT
    hits = _overlapping(app)
    if hits:
        _resolveX(app, hits)

    p.y += p.velocityY * FIXED_DT
    hits = _overlapping(app)
    if hits and _resolveY(app, hits):
        return   # frame aborted (reset or level complete)

    if not p.isGrappling:
        p.velocityY += 500 * FIXED_DT

    _tickAnimation(p)
    _keepInBounds(p)
    _updateMonsters(app)
    _checkMonsterCollision(app)


# ── Movement ───────────────────────────────────────────────────────────────────

def _applyMovement(p) -> None:
    if p.isGrappling:
        return   # grapple force is injected by engine each frame; skip ground movement
    if p.movingLeft:
        p.velocityX  -= p.acceleration * FIXED_DT
        p.facingRight = False
    elif p.movingRight:
        p.velocityX  += p.acceleration * FIXED_DT
        p.facingRight = True
    else:
        p.velocityX = 0

def _capVelocity(p) -> None:
    p.velocityX = max(-p.maxVelocityX, min(p.velocityX, p.maxVelocityX))
    p.velocityY = max(-p.maxVelocityY, min(p.velocityY, p.maxVelocityY))

def _keepInBounds(p) -> None:
    if p.x < 0:
        p.x, p.velocityX = 0, 0
    if p.x + p.playerSize > SCREEN_W:
        p.x, p.velocityX = SCREEN_W - p.playerSize, 0

def _tickAnimation(p) -> None:
    if p.velocityX != 0 and p.onGround:
        p.animationTimer += FIXED_DT
        if p.animationTimer >= p.animationSpeed:
            p.animationTimer = 0
            p.currentFrame   = (p.currentFrame + 1) % 5
    else:
        p.animationTimer = 0
        p.currentFrame   = 0


# ── Collision ──────────────────────────────────────────────────────────────────

def _overlapping(app) -> list:
    p, ps = app.player, app.player.playerSize
    return [t for t in app.tiles
            if p.x < t.x + t.tileSize and p.x + ps > t.x
            and p.y < t.y + t.tileSize and p.y + ps > t.y]

def _resolveX(app, tiles) -> None:
    p = app.player
    for tile in tiles:
        if str(tile) in ('spike', 'goal'):
            continue
        if p.velocityX > 0:
            p.x, p.velocityX = tile.x - p.playerSize, 0
        elif p.velocityX < 0:
            p.x, p.velocityX = tile.x + tile.tileSize, 0

def _resolveY(app, tiles) -> bool:
    """Return True if the frame should be aborted (reset or level complete)."""
    p = app.player
    for tile in tiles:
        t = str(tile)
        if t == 'spike':
            p.lives -= 1
            resetLevel(app)
            return True
        if t == 'goal' and p.velocityY > 0:
            app.levelComplete      = True
            app.levelCompleteTimer = 1.5
            return True
        if t == 'goal':
            continue
        if p.velocityY > 0:
            p.y, p.velocityY = tile.y - p.playerSize, 0
            p.onGround        = True
            p.jumpCounter     = 0
        elif p.velocityY < 0:
            p.y, p.velocityY = tile.y + tile.tileSize, 0
    return False


# ── Monsters ───────────────────────────────────────────────────────────────────

def _updateMonsters(app) -> None:
    solids = {(t.x, t.y) for t in app.tiles if str(t) in SOLID_TYPES}
    for m in app.monsters:
        _patrolMonster(m, solids)
        _applyMonsterGravity(m, solids)


def _solidAt(solids, px: float, py: float) -> bool:
    """True if pixel (px, py) sits inside a solid tile (screen edges count)."""
    if px < 0 or px >= SCREEN_W:
        return True
    return (int(px // TS) * TS, int(py // TS) * TS) in solids


def _patrolMonster(m, solids) -> None:
    feet     = m.y + m.height
    onGround = (_solidAt(solids, m.x + 1, feet) or
                _solidAt(solids, m.x + m.width - 1, feet))

    newX     = m.x + m.speed * m.direction * FIXED_DT
    leadX    = newX + m.width if m.direction > 0 else newX

    # Wall ahead (check head and mid-body height) → turn back, hold position.
    if _solidAt(solids, leadX, m.y + 2) or _solidAt(solids, leadX, m.y + m.height // 2):
        m.direction *= -1
        return

    # Ledge ahead while grounded → turn back so the monster stays on its platform.
    if onGround and not _solidAt(solids, leadX, feet + 1):
        m.direction *= -1
        return

    # Outer patrol leash (symmetric around the spawn).
    if newX <= m.leftBound:
        m.x, m.direction = m.leftBound, 1
    elif newX >= m.rightBound:
        m.x, m.direction = m.rightBound, -1
    else:
        m.x = newX


def _applyMonsterGravity(m, solids) -> None:
    m.velocityY = min(m.velocityY + MONSTER_GRAVITY * FIXED_DT, MONSTER_MAX_FALL)
    m.y        += m.velocityY * FIXED_DT

    # Land on the first solid tile beneath either foot.
    if m.velocityY > 0:
        feet = m.y + m.height
        if _solidAt(solids, m.x + 1, feet) or _solidAt(solids, m.x + m.width - 1, feet):
            m.y         = (int(feet // TS) * TS) - m.height
            m.velocityY = 0

    # Fell out of the world → recover to the spawn point (velocity reset).
    if m.y > SCREEN_H:
        m.x, m.y, m.velocityY = m.originX, m.originY, 0

def _checkMonsterCollision(app) -> None:
    p   = app.player
    ps  = p.playerSize
    px2, py2 = p.x + ps, p.y + ps
    for m in app.monsters:
        if p.x < m.x + m.width and px2 > m.x and p.y < m.y + m.height and py2 > m.y:
            p.lives -= 1
            resetLevel(app)
            return
