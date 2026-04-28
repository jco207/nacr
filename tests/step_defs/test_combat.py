"""
Step definitions for features/combat.feature
"""
import random
import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from unittest.mock import patch

scenarios("../features/combat.feature")


# ── Background ────────────────────────────────────────────────────────────────

@given("a fresh game state with 4 British ships", target_fixture="state")
def fresh_state():
    random.seed(0)
    from nacr import GameState
    return GameState(4)


# ── Ship position helpers ──────────────────────────────────────────────────────

@given(parsers.parse("Bismarck is at position {x:g}, {y:g}"))
def bismarck_pos(state, x, y):
    state.X[0], state.Y[0] = x, y


@given(parsers.parse("ship {idx:d} is at position {x:g}, {y:g}"))
def ship_pos(state, idx, x, y):
    state.X[idx], state.Y[idx] = x, y



# ── _in_range steps ───────────────────────────────────────────────────────────

@given(parsers.parse("the visibility range is {sw:d}"))
def set_sw(state, sw):
    # Store on ctx; passed explicitly to _in_range
    state._test_sw = sw


@when("in-range is checked for Bismarck shooting ship 1", target_fixture="range_result")
def check_in_range(state):
    from combat import _in_range
    sw = getattr(state, "_test_sw", 10000)
    return _in_range(state, 0, 1, sw)


@then("the target is in range")
def target_in_range(range_result):
    in_range, _ = range_result
    assert in_range is True


@then("the target is out of range")
def target_out_of_range(range_result):
    in_range, _ = range_result
    assert in_range is False


# ── _fire steps ───────────────────────────────────────────────────────────────

@given(parsers.parse("Bismarck has {t:d} turrets"))
def bismarck_turrets(state, t):
    state.T[0] = t


@given(parsers.parse("Bismarck has {t:d} turret and gun power {g:d}"))
def bismarck_turret_gun(state, t, g):
    state.T[0] = t
    state.G[0] = g


@given(parsers.parse("ship {idx:d} has {hull:d} hull remaining"))
def ship_hull(state, idx, hull):
    state.P[idx] = float(hull)
    state.D[idx] = 0.0


@given(parsers.parse("ship {idx:d} has {t:d} turrets and gun power {g:d}"))
def ship_turret_gun(state, idx, t, g):
    state.T[idx] = t
    state.G[idx] = g


@given(parsers.parse("the weather code is {ww:d} and the hour is {hour:d}"))
def set_ww_hour(state, ww, hour):
    state.WW = ww
    state.T1 = hour


@given("random is seeded to guarantee a hit")
def seed_hit(state):
    # We patch random.random in the when-step; store marker here
    state._guarantee_hit = True


@when("Bismarck fires at ship 1", target_fixture="fire_events")
def bismarck_fires(state):
    from combat import _fire
    if getattr(state, "_guarantee_hit", False):
        with patch("combat.random.random", return_value=0.0):
            return _fire(state, 0, 1)
    return _fire(state, 0, 1)


@when("ship 1 fires at Bismarck", target_fixture="fire_events")
def ship_fires(state):
    from combat import _fire
    if getattr(state, "_guarantee_hit", False):
        with patch("combat.random.random", return_value=0.0):
            return _fire(state, 1, 0)
    return _fire(state, 1, 0)


@then("no events are returned")
def no_events(fire_events):
    assert fire_events == []


@then(parsers.parse("a SHIP_SUNK event is returned for ship {idx:d}"))
def ship_sunk_event(fire_events, idx):
    assert f"SHIP_SUNK:{idx}" in fire_events


@then("the BISMARCK_SUNK sentinel is in the events")
def bismarck_sunk_event(fire_events):
    assert "BISMARCK_SUNK" in fire_events


# ── run_combat steps ──────────────────────────────────────────────────────────

@given("Bismarck is at position 6.0, 6.0 with full health")
def bismarck_full(state):
    state.X[0], state.Y[0] = 6.0, 6.0
    state.D[0] = 0.0


@given("all British ships are far away and undamaged")
def british_far(state):
    for i in range(1, state.B + 1):
        state.X[i] = 1.0
        state.Y[i] = 1.0
        state.D[i] = 0.0


@given("Bismarck has 1 hull remaining")
def bismarck_one_hull(state):
    state.P[0] = 1.0
    state.D[0] = 0.0


@given(parsers.parse("ship {idx:d} is at position {x:g}, {y:g} with {t:d} turrets and gun power {g:d}"))
def ship_adjacent_armed(state, idx, x, y, t, g):
    state.X[idx], state.Y[idx] = x, y
    state.T[idx] = t
    state.G[idx] = g


@when("combat runs with no player target", target_fixture="combat_result")
def run_combat_no_target(state):
    from combat import run_combat
    with patch("display.prompt_target", return_value=None), \
         patch("display.message"):
        return run_combat(state)


@when("combat runs", target_fixture="combat_result")
def run_combat_step(state):
    from combat import run_combat
    with patch("display.prompt_target", return_value=None), \
         patch("display.message"), \
         patch("combat.random.random", return_value=0.0):
        return run_combat(state)


@then("run_combat returns None")
def combat_returns_none(combat_result):
    assert combat_result is None


@then("run_combat returns BISMARCK_SUNK")
def combat_returns_sunk(combat_result):
    assert combat_result == "BISMARCK_SUNK"
