import math
import random
from data import N


def visibility_range(state):
    night = int(state.T1 > 20 or state.T1 < 4)
    ww_sgn = (1 if state.WW > 0 else (-1 if state.WW < 0 else 0))
    s1 = ww_sgn - night
    return {-2: 1, -1: 100, 0: 2500, 1: 10000}.get(s1, 2500)


def update_visibility(state):
    """Mark which ships are visible from Bismarck. Returns SW."""
    sw = visibility_range(state)
    for i in range(0, state.B + 1):
        dx = state.X[i] - state.X[0]
        dy = state.Y[i] - state.Y[0]
        D = 10000 * (dx * dx + dy * dy)   # scaled so D≤400 ≈ within 0.2 grid units; matches SW thresholds
        if D <= sw and not (random.random() < 0.995 and state.Y[i] > N):
            state.SI[i] = True
        else:
            state.SI[i] = False
    state.SI[0] = True  # Bismarck always visible to player
    return sw


def detection_check(state):
    """
    Check whether Bismarck has been spotted and whether combat should trigger.
    Returns (spotted_messages, combat_triggered).
    spotted_messages is a list of strings to display.
    """
    sw = visibility_range(state)
    messages = []
    combat = False

    for k in range(1, state.B + 1):
        if state.D[k] >= state.P[k]:
            continue

        dx = state.X[0] - state.X[k]
        dy = state.Y[0] - state.Y[k]
        D = 10000 * (dx * dx + dy * dy)

        carrier = (state.G[k] == 0)
        day = not (state.T1 > 20 or state.T1 < 4)
        q6 = False
        if carrier and state.WW >= 0 and day:
            D /= 9      # aircraft triple detection radius → 9× the area
            q6 = True

        R = random.random()
        if D > sw * (1 - R * R):
            if q6:
                D *= 9
            continue

        if q6:
            D *= 9

        if state.S0 <= 0:
            if q6:
                messages.append(f"Bismarck spotted by carrier aircraft.")
            else:
                messages.append(f"Bismarck spotted by {state.names[k]}.")

        state.S0 += 1 + int(q6) + int(2 * random.random())

        if D <= 2500:
            state.T4 = 10
            if D <= 400 and D <= sw:
                combat = True

    return messages, combat


def convoy_events(state, dt):
    """
    Drift convoys westward; check interception. Returns list of event messages.
    """
    messages = []
    for k in range(len(state.C2)):
        state.C2[k] -= dt * 1.8e-3   # 10× ship rate — convoys drift west on the ocean current

        # random spy report
        if random.random() >= 0.995 and state.C2[k] >= 2:
            state.spy_convoys.add((state.C2[k], state.C1[k]))
            messages.append(f"Spies report a convoy position.")

        if state.C2[k] < 0:
            continue  # convoy gone

        dx = state.X[0] - state.C2[k]
        dy = state.Y[0] - state.C1[k]
        D = 10000 * (dx * dx + dy * dy)
        sw = visibility_range(state)
        if D > sw:
            continue

        # interception!
        state.S0 += 5
        state.C2[k] = -9   # mark convoy as scattered
        state.V1 += 25
        messages.append(f"Bismarck enters a convoy area!")
        messages.append(f"The convoy scatters in panic!")
        messages.append(f"U-boats will finish the job.")

    return messages


def weather_update(state):
    """Random weather drift."""
    R = random.random() + (state.Y[0] - 1) / (5 * N - 5) - 0.1
    if R < 0.2:
        state.WW -= 1
    elif R > 0.8:
        state.WW += 1
    state.WW = max(-1, min(2, state.WW))


def shadow_update(state):
    """
    Decay shadow counter; PBY patrol check.
    Returns list of event messages.
    """
    messages = []

    # shadow can be broken by good weather
    if state.S0 > 0:
        decay_chance = (1 - 1.0 / (state.S0 + 1)) * random.random()
        if decay_chance < (3 - state.WW) ** 2 / 50.0:
            state.S0 = 0

    # PBY patrol aircraft (daytime, not too far south, decent weather)
    day = not (state.T1 > 20 or state.T1 < 4)
    if (5 <= state.T1 <= 20 and
            day and
            0.08 * (N + state.X[0] - state.Y[0]) * (state.WW + 1) / N >= random.random()):
        messages.append(f"PBY search aircraft spots Bismarck.")
        state.S0 += 4

    if state.S0 == 0:
        messages.append("Bismarck evades shadow.")

    state.S0 -= int(state.S0 >= 0)  # decrement if non-negative
    return messages


def swordfish_attack(state):
    """
    Carrier aircraft torpedo attack.
    Returns (messages, bismarck_sunk).
    """
    messages = []
    day = not (state.T1 > 20 or state.T1 < 4)
    if not day or state.S0 < 2:
        return messages, False

    for k in range(1, state.B + 1):
        if state.G[k] != 0:
            continue  # only carriers launch Swordfish
        if state.D[k] >= state.P[k]:
            continue

        dx = state.X[0] - state.X[k]
        dy = state.Y[0] - state.Y[k]
        D = dx * dx + dy * dy
        if D > 4:
            continue

        # attack!
        threshold = 1 - 0.67 * (1 - 1.0 / (2 + state.WW)) * state.T4 / 30.0
        if random.random() < threshold:
            continue

        messages.append("Swordfish torpedo bombers attack!")
        hits = 0
        for _ in range(int(6 * random.random()) + 1):
            if random.random() < 0.1:
                hits += 1
                dmg = int(10 * random.random() + 5)
                state.D[0] += dmg
        messages.append(f"Bismarck takes {hits} torpedo hit{'s' if hits != 1 else ''}.")

        if state.D[0] >= state.P[0]:
            return messages, True

    return messages, False
