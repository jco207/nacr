import math
import sys
import time
if sys.platform == 'win32':
    import msvcrt
else:
    import select
from data import N, PORT_ROWS, PI


def clear():
    print("\033[2J\033[H", end="")


def _weather_str(WW, T1):
    if WW < 0:
        cond = "FOGGY"
    elif WW == 0:
        cond = "HAZY"
    else:
        cond = "CLEAR"
    tod = "NIGHT" if (T1 > 20 or T1 < 4) else "DAY"
    return f"{cond} {tod}"


def _effective_speed(state, k):
    if state.D[k] >= state.P[k] or state.F[k] <= 0:
        return 0.0
    ratio = state.D[k] / state.P[k]
    return state.S[k] * (1.0 - ratio * ratio)


def render(state, debug=False):
    clear()

    # --- date / time header ---
    time_str = f"{state.T1:02d}:{state.T0:02d}"
    print(f"  DATE: {state.D0} May 1941    TIME: {time_str}\n")

    # --- build 12×12 map grid ---
    # grid[row][col] holds the character to display (1-indexed → 0-indexed internally)
    grid = [["." for _ in range(N)] for _ in range(N)]

    # mark ports on the right edge
    for py in PORT_ROWS:
        r = py - 1  # convert to 0-indexed
        if 0 <= r < N:
            grid[r][N - 1] = "*"

    # mark convoys reported by spies (snapshot position at time of report)
    for cx, cy in state.spy_convoys:
        col = min(N - 1, max(0, int(cx + 0.5) - 1))
        row = min(N - 1, max(0, int(cy + 0.5) - 1))
        grid[row][col] = "c"

    # place visible ships (skip Bismarck here; drawn separately)
    for i in range(1, state.B + 1):
        if state.SI[i]:
            col = min(N - 1, max(0, int(state.X[i] + 0.5) - 1))
            row = min(N - 1, max(0, int(state.Y[i] + 0.5) - 1))
            grid[row][col] = state.names[i][0]

    # place Bismarck
    bc = min(N - 1, max(0, int(state.X[0] + 0.5) - 1))
    br = min(N - 1, max(0, int(state.Y[0] + 0.5) - 1))
    grid[br][bc] = "B"

    # print map
    for row in grid:
        print("  " + " ".join(row))

    print()

    # --- HUD ---
    spd = _effective_speed(state, 0)
    bearing = int(360.5 - state.A[0] * 180 / PI) % 360
    dmg_pct = int(100 * state.D[0] / state.P[0]) if state.P[0] > 0 else 0
    fuel_hrs = int(state.F[0] * 24)

    print(f"  FUEL:    {fuel_hrs} hours        SPEED:   {spd:.1f} kts")
    print(f"  HEADING: {bearing}°           TURRETS: {state.T[0]}")
    print(f"  DAMAGE:  {dmg_pct}%            WEATHER: {_weather_str(state.WW, state.T1)}")
    print()

    if debug:
        print(f"  {'#':<3} {'SHIP':<22} {'X':>5} {'Y':>5} {'DIST':>6}")
        print("  " + "-" * 45)
        for k in range(1, state.B + 1):
            if state.D[k] >= state.P[k]:
                status = "SUNK"
                print(f"  {k:<3} {state.names[k]:<22} {'':>5} {'':>5} {status:>6}")
                continue
            dx = state.X[k] - state.X[0]
            dy = state.Y[k] - state.Y[0]
            dist_raw = math.sqrt(dx * dx + dy * dy)
            visible = "*" if state.SI[k] else " "
            print(f"  {k:<3} {state.names[k]:<22} {state.X[k]:>5.1f} {state.Y[k]:>5.1f} {dist_raw:>5.1f}{visible}")
        print()


def message(text):
    """Print a message and wait for Enter."""
    print(f"  >> {text}")
    try:
        input("     [press Enter] ")
    except EOFError:
        pass
    print()


def _timed_readline(timeout):
    """
    Read a line from stdin, returning it (stripped) within `timeout` seconds.
    Returns None if the timeout expires with no input.
    """
    if sys.platform == 'win32':
        chars = []
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch in ('\r', '\n'):
                    sys.stdout.write('\n')
                    sys.stdout.flush()
                    return ''.join(chars)
                if ch in ('\x00', '\xe0'):
                    msvcrt.getwch()   # discard second byte of a special-key sequence
                elif ch == '\x08':   # backspace
                    if chars:
                        chars.pop()
                        sys.stdout.write('\x08 \x08')
                        sys.stdout.flush()
                elif ch == '\x03':   # Ctrl+C
                    raise KeyboardInterrupt
                else:
                    chars.append(ch)
                    sys.stdout.write(ch)
                    sys.stdout.flush()
            else:
                time.sleep(0.05)
        return None
    else:
        ready, _, _ = select.select([sys.stdin], [], [], timeout)
        if not ready:
            return None
        return sys.stdin.readline()


def prompt_heading(timeout):
    """Ask player for a new compass heading (0–359). Returns None to keep current."""
    sys.stdout.write(f"  > New heading (0-359, or Enter to hold) [{timeout}s]: ")
    sys.stdout.flush()
    raw = _timed_readline(timeout)
    if raw is None:
        print()   # newline after the unanswered prompt
        return None
    raw = raw.strip()
    if not raw:
        return None
    try:
        val = int(raw)
        return max(0, min(359, val))
    except ValueError:
        return None


def prompt_target(ship_names, B):
    """Ask player to name a target ship. Returns ship index 1..B or None."""
    while True:
        try:
            raw = input("  > Target ship (name or prefix): ").strip()
        except EOFError:
            return None
        if not raw:
            return None
        needle = raw.lower()
        for i in range(1, B + 1):
            name = ship_names[i].lower()
            match_len = min(len(needle), 3)
            if name[:match_len] == needle[:match_len]:
                return i
        print(f"  No ship matched '{raw}'. Try again.")
