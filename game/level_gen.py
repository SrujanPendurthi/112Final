import random
from collections import deque

from game.constants import ROWS, COLS, PLAY_COLS

# Spawn lives at (60, 300) → col 2, row 10, standing on the surface (row 11).
SPAWN_ROW, SPAWN_COL = 10, 2
SURFACE_ROW          = 11
GOAL_COL             = PLAY_COLS - 1          # 12

# Conservative model of the player's double-jump (under-approximates the real
# arc, so any level the solver accepts is genuinely beatable).
JUMP_UP   = 2     # rows the player can reliably rise and land on
JUMP_SPAN = 3     # columns of horizontal reach at the apex

MAX_ATTEMPTS = 20


def generate_level(seed: int) -> list[list[int]]:
    """
    Return a ROWS×COLS tile grid seeded by level number, **guaranteed solvable**.

    Cell codes:
      0 empty  1 block  2 spike  3 breakable  4 surface
      5 monster_spawn   6 goal

    A candidate is built, then checked with a physics-aware reachability solver
    (`_is_solvable`).  Unsolvable candidates are regenerated deterministically;
    if every attempt fails we fall back to a bare, trivially-beatable corridor.
    """
    for attempt in range(MAX_ATTEMPTS):
        rng  = random.Random(seed if attempt == 0 else seed * 1000 + attempt)
        grid = _build(rng, seed)
        if _is_solvable(grid):
            return grid
    return _fallback_level()


# ── Construction ─────────────────────────────────────────────────────────────────

def _build(rng: random.Random, seed: int) -> list[list[int]]:
    diff = min(seed, 10)
    grid = [[0] * COLS for _ in range(ROWS)]

    # Left wall
    for r in range(ROWS):
        grid[r][0] = 1

    # Solid floor (rows 12–13)
    for c in range(COLS):
        grid[12][c] = grid[13][c] = 1

    # Surface row 11 — walkable floor with the goal tile at the right edge.
    for c in range(1, PLAY_COLS):
        grid[SURFACE_ROW][c] = 4
    grid[SURFACE_ROW][GOAL_COL] = 6

    # ── Platform chain ─────────────────────────────────────────────────────────
    # Platforms live on rows 2..9 ONLY.  Leaving the walk row (row 10) and the
    # surface row (row 11) clear keeps an always-open corridor from the spawn to
    # the goal, so every level is solvable by construction; the platforms above
    # are optional challenge.  Each band stays within double-jump reach of the
    # previous one.
    band_width = (PLAY_COLS - 2) // 4
    prev_row   = SURFACE_ROW
    platforms  = []

    for band in range(4):
        col_start = 1 + band * band_width
        col_end   = min(col_start + band_width + rng.randint(1, 3), PLAY_COLS - 1)

        lo = max(2, prev_row - 2)
        hi = min(9, prev_row + 1)          # never row 10 or 11
        row = rng.randint(lo, hi)

        ptype = 3 if rng.random() < 0.25 else 1
        for c in range(col_start, col_end):
            grid[row][c] = ptype

        platforms.append((row, col_start, col_end))
        prev_row = row

    # ── Hazards ────────────────────────────────────────────────────────────────
    spike_rate   = 0.20 + 0.05 * diff
    monster_rate = 0.25 + 0.04 * diff

    for row, cs, ce in platforms:
        width = ce - cs

        # Spikes embedded in the platform
        if width >= 3 and rng.random() < spike_rate:
            for _ in range(rng.randint(1, min(2, width - 1))):
                grid[row][rng.randint(cs, ce - 1)] = 2

        # Monster spawn one tile above the platform
        if row > 2 and width >= 2 and rng.random() < monster_rate:
            mc = rng.randint(cs, ce - 1)
            if grid[row - 1][mc] == 0:
                grid[row - 1][mc] = 5

        # Floating breakable cluster two tiles above
        if row >= 4 and rng.random() < 0.30:
            br  = row - 2
            bc  = cs + rng.randint(0, max(0, width - 2))
            bce = min(bc + rng.randint(2, 4), PLAY_COLS - 1)
            for c in range(bc, bce):
                if grid[br][c] == 0:
                    grid[br][c] = 3

    _clear_spawn_pocket(grid)
    return grid


def _clear_spawn_pocket(grid: list[list[int]]) -> None:
    """Guarantee the player never spawns inside a tile, on a spike, or on top of
    a monster.  Clears a 3-wide × 2-tall pocket above the spawn surface."""
    for r in (SPAWN_ROW - 1, SPAWN_ROW):          # rows 9 and 10
        for c in (SPAWN_COL - 1, SPAWN_COL, SPAWN_COL + 1):   # cols 1, 2, 3
            grid[r][c] = 0


def _fallback_level() -> list[list[int]]:
    """A bare corridor with no hazards — always beatable.  Used only if every
    randomized candidate somehow fails the solvability check."""
    grid = [[0] * COLS for _ in range(ROWS)]
    for r in range(ROWS):
        grid[r][0] = 1
    for c in range(COLS):
        grid[12][c] = grid[13][c] = 1
    for c in range(1, PLAY_COLS):
        grid[SURFACE_ROW][c] = 4
    grid[SURFACE_ROW][GOAL_COL] = 6
    return grid


# ── Solvability solver ───────────────────────────────────────────────────────────
#
# A conservative tile-level reachability search.  The player occupies one cell;
# a "stance" is a free cell with solid support directly beneath it.  From a
# stance the player may walk (and fall) sideways or perform a double jump.  The
# level is solvable when the cell directly above the goal can be reached — from
# there the player drops into the goal and wins.

_SOLID = (1, 3, 4)        # block, breakable, surface


def _solid(grid, r, c) -> bool:
    if c < 0 or c >= COLS:
        return True        # side walls
    if r >= ROWS:
        return True        # floor
    if r < 0:
        return False       # open sky
    return grid[r][c] in _SOLID


def _free(grid, r, c) -> bool:
    if r < 0 or r >= ROWS or c < 0 or c >= COLS:
        return False
    v = grid[r][c]
    return v not in _SOLID and v != 2      # not solid and not a spike


def _stance(grid, r, c) -> bool:
    return _free(grid, r, c) and _solid(grid, r + 1, c)


def _drop(grid, r, c):
    """Fall straight down column c from row r; return the landing row, or None
    if the fall would end on a spike / out of bounds."""
    if not _free(grid, r, c):
        return None
    rr = r
    while not _solid(grid, rr + 1, c):
        if not _free(grid, rr + 1, c):     # spike or void below → fatal
            return None
        rr += 1
        if rr >= ROWS:
            return None
    return rr


def _is_solvable(grid: list[list[int]]) -> bool:
    start  = (SPAWN_ROW, SPAWN_COL)
    target = (SURFACE_ROW - 1, GOAL_COL)   # cell above the goal → win position

    if not _stance(grid, *start):
        return False

    seen = {start}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()

        for pos in _reachable_positions(grid, r, c):
            if pos == target:
                return True
            if pos not in seen and _stance(grid, *pos):
                seen.add(pos)
                queue.append(pos)
    return False


def _reachable_positions(grid, r, c):
    """Yield candidate landing positions reachable from stance (r, c)."""
    # Walk / step off an edge to either side.
    for dc in (-1, 1):
        nc = c + dc
        if not _free(grid, r, nc):
            continue
        yield (r, nc)                      # may itself be the target
        landing = _drop(grid, r, nc)
        if landing is not None:
            yield (landing, nc)

    # Double jump: rise up to JUMP_UP rows, then reach out up to JUMP_SPAN cols.
    for up in range(1, JUMP_UP + 1):
        ar = r - up
        if not _free(grid, ar, c):
            break                          # ceiling blocks further ascent
        yield (ar, c)
        for direction in (-1, 1):
            for span in range(1, JUMP_SPAN + 1):
                nc = c + direction * span
                if not _free(grid, ar, nc):
                    break                  # wall mid-arc
                yield (ar, nc)
                landing = _drop(grid, ar, nc)
                if landing is not None:
                    yield (landing, nc)
