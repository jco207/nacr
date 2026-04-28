import math

N = 12          # grid size (N×N)
C = 9           # convoy groups (indices 0–8, but stored as 0..C with C=9 in BASIC; use range(C))
PORT_ROWS = [1, 7, 9, 12]   # Y rows where Bismarck can escape through the right wall
PI = math.pi

# Each entry: [name, turrets, gun_power, speed_kts, hull, fuel_days]
# Index 0 = Bismarck (player). Index 1-9 = British fleet.
SHIP_SPECS = [
    ["Bismarck",          4, 25, 30.10, 100, 7],
    ["Prince of Wales",   2, 20, 29.20,  80, 5],
    ["Hood",              4, 20, 31.07,  30, 7],
    ["Victorious",        0,  0, 30.50,  15, 7],
    ["King George V",     3, 22, 29.20,  80, 5],
    ["Repulse",           3, 20, 29.00,  25, 7],
    ["Rodney",            3, 30, 23.80,  75, 5],
    ["Ramillies",         4, 20, 21.50,  65, 5],
    ["Ark Royal",         0,  0, 30.75,  15, 7],
    ["Renown",            3, 20, 29.00,  25, 7],
]
