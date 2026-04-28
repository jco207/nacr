#!/usr/bin/env python3
import random
import sys

from data import N, C, PORT_ROWS, PI, SHIP_SPECS
import display
import movement
import combat
import events


class GameState:
    def __init__(self, num_ships):
        self.B = num_ships  # number of British ships in play (4-9)

        # per-ship arrays (index 0 = Bismarck)
        self.names = [spec[0] for spec in SHIP_SPECS]
        self.T  = [spec[1] for spec in SHIP_SPECS]   # turrets
        self.G  = [spec[2] for spec in SHIP_SPECS]   # gun power
        self.S  = [spec[3] for spec in SHIP_SPECS]   # speed (knots)
        self.P  = [spec[4] for spec in SHIP_SPECS]   # hull (max damage)
        self.D  = [0.0]    * len(SHIP_SPECS)          # current damage
        self.F  = [spec[5] for spec in SHIP_SPECS]   # fuel (days)
        self.X  = [0.0]    * len(SHIP_SPECS)          # x position
        self.Y  = [0.0]    * len(SHIP_SPECS)          # y position
        self.A  = [0.0]    * len(SHIP_SPECS)          # heading (radians)
        self.SI = [False]  * len(SHIP_SPECS)          # visible flag

        # convoy state: C1=row(Y), C2=col(X)
        self.C1 = [N - N / 2 * random.random() for _ in range(C)]
        self.C2 = [N - N / 2 * random.random() for _ in range(C)]
        self.spy_convoys = set()   # (x, y) snapshots of convoy positions reported by spies

        # game state
        self.V1 = 0.0    # German score
        self.V2 = 0.0    # British score (set at game end)
        self.S0 = -1     # -1 = never spotted; 0 = shadow just broken; >0 = turn count shadowed
        self.WW = -1     # weather (-1=foggy, 0=hazy, 1+=clear)
        self.T4 = 30     # minutes per turn
        self.D0 = 9  + int(15 * random.random())   # day in May
        self.T0 = int(60 * random.random())         # minute
        self.T1 = 5  + int(3  * random.random())   # hour

        # Bismarck starting position: top-right, heading SW
        self.X[0] = float(N)
        self.Y[0] = 1.0
        self.A[0] = 3 * PI / 4

        # British ships: random positions; ships 2, 4, 9 start in formation
        for i in range(1, self.B + 1):
            self.SI[i] = False
            if i in (2, 4, 9):
                self.X[i] = self.X[i - 1]
                self.Y[i] = self.Y[i - 1]
                self.A[i] = self.A[i - 1]
            else:
                self.X[i] = N - 2 - i * random.random()
                self.Y[i] = i + i + i * random.random()
                self.A[i] = PI * (1 - 2 * random.random()) / 4


def game_over(state, reason):
    display.clear()
    print()
    if reason == "PORT":
        print(f"  {state.names[0]} is driven back to port.")
        state.V2 = state.D[0] ** 2 / state.P[0] + 20
    elif reason == "SUNK":
        print(f"  {state.names[0]} sinks slowly into the cold North Atlantic Ocean.")
        state.V2 = 200
    elif reason == "FUEL_FOG":
        print(f"  {state.names[0]} hits an iceberg.")
        state.V2 = 200
    elif reason == "FUEL_DAY":
        print(f"  Wellington bombers attack!")
        state.V2 = 200
    elif reason == "FUEL_NIGHT":
        print(f"  British submarines attack!")
        state.V2 = 200

    # partial credit for damage dealt to surviving British ships
    for i in range(1, state.B + 1):
        if state.D[i] < state.P[i]:
            state.V1 += state.D[i] ** 2 / state.P[i] / 2.0

    print()
    print(f"  German points:  {int(state.V1)}")
    print(f"  British points: {int(state.V2)}")
    print()

    R = (state.V1 + 0.01) / (state.V2 + 0.01)
    if R < 1:
        winner = "British"
        R = 1.0 / R
    else:
        winner = "German"

    if R > 3:
        margin = "major"
    elif R > 1.5:
        margin = "minor"
    else:
        margin = "marginal"

    print(f"  {winner.capitalize()} {margin} victory.")
    print()


def check_fuel_loss(state):
    """Returns a reason string if Bismarck is out of fuel, else None."""
    if state.F[0] > 0:
        return None
    day = not (state.T1 > 20 or state.T1 < 4)
    if state.WW < 0:
        return "FUEL_FOG"
    if day:
        return "FUEL_DAY"
    return "FUEL_NIGHT"


def main():
    debug = "-debug" in sys.argv

    print("\033[2J\033[H", end="")
    print("  ** NORTH ATLANTIC CONVOY RAIDER **")
    print("  Copyright 1981, Microcomputer Games, Inc.")
    print()
    print(f"  You are Captain of the Bismarck.")
    print()

    while True:
        try:
            raw = input("  How many ships will you fight (4-9)? ").strip()
            num = int(raw)
            num = max(4, min(9, num))
            break
        except (ValueError, EOFError):
            print("  Please enter a number between 4 and 9.")

    while True:
        try:
            raw = input("  How many seconds to wait per turn? ").strip()
            turn_timeout = int(raw)
            if turn_timeout > 0:
                break
        except (ValueError, EOFError):
            pass
        print("  Please enter a positive number of seconds.")

    state = GameState(num)

    print()
    print("  This is the British fleet:")
    for i in range(1, state.B + 1):
        print(f"    HMS {state.names[i]}")
    print()
    input("  [press Enter to begin] ")

    # ------------------------------------------------------------------ game loop
    while True:
        state.T4 = 30   # reset turn length; detection/combat may shorten it this turn

        # update visibility
        events.update_visibility(state)

        # render screen
        display.render(state, debug)

        # get player heading
        new_bearing = display.prompt_heading(turn_timeout)
        if new_bearing is not None:
            state.A[0] = (360 - new_bearing) * PI / 180.0

        # AI headings (only when shadowed)
        movement.ai_headings(state)

        # advance time
        dt = movement.advance_time(state)

        # move all ships
        escaped = movement.move_ships(state, dt)
        if escaped:
            game_over(state, "PORT")
            break

        # fuel check
        fuel_reason = check_fuel_loss(state)
        if fuel_reason:
            game_over(state, fuel_reason)
            break

        # drift convoys, check interception
        convoy_msgs = events.convoy_events(state, dt)
        for msg in convoy_msgs:
            display.message(msg)

        # detection
        det_msgs, do_combat = events.detection_check(state)
        for msg in det_msgs:
            display.message(msg)

        # combat
        if do_combat:
            result = combat.run_combat(state)
            if result == "BISMARCK_SUNK":
                game_over(state, "SUNK")
                break

        # weather
        events.weather_update(state)

        # shadow update and PBY patrol
        shadow_msgs = events.shadow_update(state)
        for msg in shadow_msgs:
            display.message(msg)

        # Swordfish torpedo attack (only when heavily shadowed and daytime)
        sword_msgs, bismarck_sunk = events.swordfish_attack(state)
        for msg in sword_msgs:
            display.message(msg)
        if bismarck_sunk:
            game_over(state, "SUNK")
            break

        # damage check (torpedo hits may have finished her)
        if state.D[0] >= state.P[0]:
            game_over(state, "SUNK")
            break


if __name__ == "__main__":
    main()
