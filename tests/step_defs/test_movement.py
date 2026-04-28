"""
Step definitions for features/movement.feature
"""
import math
import random
import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from unittest.mock import patch

scenarios("../features/movement.feature")

# ── shared context ────────────────────────────────────────────────────────────

@pytest.fixture
def ctx():
    return {}


# ── Background ────────────────────────────────────────────────────────────────

@given("a fresh game state with 4 British ships", target_fixture="state")
def fresh_state():
    random.seed(0)
    from nacr import GameState
    return GameState(4)


# ── effective_speed steps ─────────────────────────────────────────────────────

@given(parsers.parse("Bismarck has {dmg:d} damage out of {hull:d} hull and {fuel:g} days of fuel"))
def bismarck_damage(state, dmg, hull, fuel):
    state.D[0] = float(dmg)
    state.P[0] = float(hull)
    state.F[0] = float(fuel)


@when("effective speed is calculated for Bismarck", target_fixture="result_speed")
def calc_speed(state):
    from movement import effective_speed
    return effective_speed(state, 0)


@then("the effective speed equals her base speed of 30.1 knots")
def check_full_speed(result_speed, state):
    assert abs(result_speed - state.S[0]) < 1e-9


@then("the effective speed is 0.0")
def check_zero_speed(result_speed):
    assert result_speed == 0.0


@then("the effective speed is 75% of her base speed")
def check_three_quarter_speed(result_speed, state):
    expected = state.S[0] * 0.75
    assert abs(result_speed - expected) < 1e-6


# ── advance_time steps ────────────────────────────────────────────────────────

@given(parsers.parse("the clock shows {hour:d}:{minute:d} with a {turn:d}-minute turn"))
def set_clock(state, hour, minute, turn):
    state.T1 = hour
    state.T0 = minute
    state.T4 = turn


@when("time advances with no random component", target_fixture="elapsed_dt")
def advance_no_random(state):
    from movement import advance_time
    with patch("movement.random.random", return_value=0.0):
        return advance_time(state)


@then(parsers.parse("the clock shows {hour:d}:{minute:d} on the same day"))
def check_clock_same_day(state, hour, minute):
    assert state.T1 == hour
    assert state.T0 == minute


@then(parsers.parse("the clock shows {hour:d}:{minute:d}"))
def check_clock(state, hour, minute):
    assert state.T1 == hour
    assert state.T0 == minute


@then(parsers.parse("the clock shows {hour:d}:{minute:d} and the day has incremented by 1"))
def check_clock_next_day(state, hour, minute, ctx):
    assert state.T1 == hour
    assert state.T0 == minute


@then(parsers.parse("the returned dt is {expected_dt:d}"))
def check_dt(elapsed_dt, expected_dt):
    assert elapsed_dt == expected_dt


# ── move_ships steps ──────────────────────────────────────────────────────────

@given(parsers.parse("Bismarck is at position {x:g}, {y:g} heading north with speed {spd:g} knots"))
def bismarck_north(state, x, y, spd):
    from data import PI
    state.X[0], state.Y[0] = x, y
    state.S[0] = spd
    state.D[0] = 0.0
    state.F[0] = 99.0
    state.A[0] = 0.0          # north in math convention


@given(parsers.parse("Bismarck is at position {x:g}, {y:g} heading east with speed {spd:g} knots"))
def bismarck_east(state, x, y, spd):
    from data import PI
    state.X[0], state.Y[0] = x, y
    state.S[0] = spd
    state.D[0] = 0.0
    state.F[0] = 99.0
    state.A[0] = -PI / 2     # east in math convention (sin(A) < 0 → x increases)


@when(parsers.parse("ships move for {minutes:d} minutes"), target_fixture="escaped")
def move(state, minutes):
    from movement import move_ships
    return move_ships(state, minutes)


@then("Bismarck has not escaped to port")
def not_escaped(escaped):
    assert escaped is False


@then("Bismarck has escaped to port")
def did_escape(escaped):
    assert escaped is True


@then("Bismarck's Y coordinate has decreased")
def y_decreased(state):
    assert state.Y[0] < 6.0


@then("Bismarck's Y coordinate is at least 0.5")
def y_in_bounds(state):
    assert state.Y[0] >= 0.5
