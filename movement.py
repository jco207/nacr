import math
import random
from data import N, PORT_ROWS, PI


def advance_time(state):
    """Advance game clock by T4 + random(T4) minutes. Returns dt in minutes."""
    dt = state.T4 + int(state.T4 * random.random())
    state.T0 += dt
    while state.T0 > 59:
        state.T1 += 1
        state.T0 -= 60
        if state.T1 > 23:
            state.D0 += 1
            state.T1 -= 24
    return dt


def effective_speed(state, k):
    if state.D[k] >= state.P[k] or state.F[k] <= 0:
        return 0.0
    ratio = state.D[k] / state.P[k]
    return state.S[k] * (1.0 - ratio * ratio)


def ai_headings(state):
    """Update heading for each British ship toward Bismarck (intercept course)."""
    if state.S0 < 0:
        return

    bx, by = state.X[0], state.Y[0]
    spd0 = effective_speed(state, 0)
    bcos = spd0 * math.cos(state.A[0])
    bsin = spd0 * math.sin(state.A[0])

    for k in range(1, state.B + 1):
        dy = state.Y[k] - by
        dx = state.X[k] - bx
        spdk = effective_speed(state, k)

        dist = math.sqrt(dx * dx + dy * dy)
        if dist == 0:
            continue
        dx_n = dx / dist
        dy_n = dy / dist

        # perpendicular component of Bismarck's velocity relative to bearing line
        perp = bcos * (-dy_n) + bsin * dx_n
        if abs(perp) >= spdk:
            # can't intercept, aim directly
            sx, sy = dy_n, dx_n
        else:
            parallel = math.sqrt(spdk * spdk - perp * perp)
            b_parallel = bcos * dx_n + bsin * dy_n
            if parallel <= b_parallel:
                sx, sy = dy_n, dx_n
            else:
                # compute intercept point
                t = dist / (parallel - b_parallel)
                ix = int(by - t * bcos)
                jx = int(bx - t * bsin)
                if 1 <= ix <= N and 1 <= jx <= N:
                    sx = perp * (-dy_n) + parallel * dx_n
                    sy = perp * dx_n + parallel * dy_n
                else:
                    sx, sy = dy_n, dx_n

        sx = sx if sx != 0 else 1e-6
        angle = math.atan(sy / sx) + (PI if sx < 0 else 0)

        # if Bismarck is dying and close, turn away
        if (state.P[k] - state.D[k] <= 15 or state.T[k] == 0) and dist < 1:
            angle += PI

        state.A[k] = angle


def move_ships(state, dt):
    """
    Move all ships dt minutes. Bounce off walls.
    Returns True if Bismarck escapes to port.
    """
    for k in range(0, state.B + 1):
        spd = effective_speed(state, k)
        if spd <= 0:
            continue

        bsin = spd * math.sin(state.A[k])
        bcos = spd * math.cos(state.A[k])

        state.X[k] -= bsin * dt * 1.8e-4   # knots × minutes → grid units (1 unit ≈ 30 nm)
        state.Y[k] -= bcos * dt * 1.8e-4
        state.F[k] -= dt / 1440.0          # fuel stored in days; 1440 minutes per day

        in_bounds = (0.5 <= state.X[k] < N + 0.5 and
                     0.5 <= state.Y[k] < N + 0.5)
        if in_bounds:
            continue

        # bounce X walls
        if state.X[k] < 0.5 or state.X[k] >= N + 0.5:
            bsin = -bsin
            state.X[k] = 0.5 + N * int(state.X[k] > 1)

        # top wall always bounces; bottom wall only bounces when moving south (bcos < 0)
        if state.Y[k] < 0.5 or (state.Y[k] >= N + 0.5 and bcos < 0):
            bcos = -bcos
            state.Y[k] = 0.5 + N * int(state.Y[k] > 1)

        # check if Bismarck has reached the right edge → port escape?
        if k == 0 and state.X[k] >= N + 0.5:
            for py in PORT_ROWS:
                if py == int(state.Y[k] + 0.5):
                    return True   # escaped to port

        # recompute heading after bounce
        bcos = bcos if bcos != 0 else 1e-6
        state.A[k] = math.atan(bsin / bcos) + (PI if bcos < 0 else 0)

    return False
