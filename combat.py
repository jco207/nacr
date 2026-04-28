import math
import random
import display
from events import visibility_range


def _in_range(state, shooter, target, sw):
    dx = state.X[shooter] - state.X[target]
    dy = state.Y[shooter] - state.Y[target]
    dist = 100 * math.sqrt(dx * dx + dy * dy)   # equivalent to D=10000*(dx²+dy²); max gun range is dist≤20
    return dist <= 20 and dist <= math.sqrt(sw), dist


def _fire(state, shooter, target):
    """
    One ship fires at another.
    Returns list of event strings; modifies state in place.
    Special sentinel strings: 'BISMARCK_SUNK', 'SHIP_SUNK:<index>'.
    """
    if state.T[shooter] == 0:
        return []

    sw = visibility_range(state)
    ok, dist = _in_range(state, shooter, target, sw)
    if not ok:
        return []

    night = state.T1 > 20 or state.T1 < 4
    R = (1.0 - dist / 20.0) * (1.0 - 1.0 / (state.WW + 3))
    if shooter > 0 and night:
        R *= 0.5
    if shooter == 0:
        R = R ** 0.75   # player accuracy bonus: exponent < 1 raises hit probability

    ev = []
    for _ in range(state.T[shooter]):
        if R < random.random():
            continue
        if random.random() > 0.25:
            dmg = 1.0 + state.G[shooter] * math.sqrt(random.random()) / 4.0
            state.D[target] += dmg
            ev.append(f"{state.names[target]} takes a minor hit!")
        else:
            dmg = 4.0 + state.G[shooter] * math.sqrt(random.random())
            state.D[target] += dmg
            subtype = random.random()
            if subtype <= 0.25:
                state.F[target] *= 0.5 * (1.0 + random.random())
                ev.append(f"{state.names[target]} takes a major hit! (fuel damage)")
            elif subtype <= 0.5:
                if state.T[target] > 0:
                    state.T[target] -= 1
                ev.append(f"{state.names[target]} takes a major hit! (turret destroyed)")
            else:
                ev.append(f"{state.names[target]} takes a major hit!")

        if state.D[target] >= state.P[target]:
            if target == 0:
                ev.append("BISMARCK_SUNK")
            else:
                state.Y[target] = 10000
                score = state.P[target] / 2.0 + (50 if state.G[target] == 0 else 0) + 50   # carriers earn an extra 50 points
                state.V1 += score
                ev.append(f"SHIP_SUNK:{target}")
            break

    return ev


def run_combat(state):
    """
    Full combat round. Prompts player for a target if Bismarck has turrets.
    Returns 'BISMARCK_SUNK' or None.
    """
    state.T4 = 5
    sw = visibility_range(state)

    target_idx = None
    if state.T[0] > 0:
        target_idx = display.prompt_target(state.names, state.B)
        if target_idx is not None:
            ok, _ = _in_range(state, 0, target_idx, sw)
            if not ok:
                display.message(f"{state.names[target_idx]} is out of range.")
                target_idx = None

    all_shooters = []
    if target_idx is not None:
        all_shooters.append((0, target_idx))
    for m in range(1, state.B + 1):
        if state.D[m] < state.P[m]:
            all_shooters.append((m, 0))

    for shooter, target in all_shooters:
        for ev in _fire(state, shooter, target):
            if ev == "BISMARCK_SUNK":
                return "BISMARCK_SUNK"
            if ev.startswith("SHIP_SUNK:"):
                idx = int(ev.split(":")[1])
                display.message(f"{state.names[idx]} explodes and sinks!")
            else:
                display.message(ev)

    return None
