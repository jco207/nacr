"""
Step definitions for features/scoring.feature
"""
import io
import random
import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from unittest.mock import patch

scenarios("../features/scoring.feature")


@pytest.fixture
def ctx():
    return {}


# ── Background ────────────────────────────────────────────────────────────────

@given("a fresh game state with 4 British ships", target_fixture="state")
def fresh_state():
    random.seed(0)
    from nacr import GameState
    return GameState(4)


# ── check_fuel_loss steps ─────────────────────────────────────────────────────

@given(parsers.parse("Bismarck has {fuel:g} days of fuel"))
def bismarck_fuel(state, fuel):
    state.F[0] = fuel


@given(parsers.parse("the weather code is {ww:d}"))
def set_weather(state, ww):
    state.WW = ww


@given(parsers.parse("the hour is {hour:d}"))
def set_hour(state, hour):
    state.T1 = hour


@when("fuel loss is checked", target_fixture="fuel_reason")
def check_fuel(state):
    from nacr import check_fuel_loss
    return check_fuel_loss(state)


@then("no fuel loss reason is returned")
def no_fuel_reason(fuel_reason):
    assert fuel_reason is None


@then(parsers.parse("the fuel loss reason is {reason}"))
def check_fuel_reason(fuel_reason, reason):
    assert fuel_reason == reason


# ── game_over scoring steps ───────────────────────────────────────────────────

@given(parsers.parse("Bismarck has {dmg:d} damage out of {hull:d} hull"))
def bismarck_dmg(state, dmg, hull):
    state.D[0] = float(dmg)
    state.P[0] = float(hull)


@given("Bismarck has full damage")
def bismarck_full_dmg(state):
    state.D[0] = state.P[0]


@given("Bismarck is out of fuel")
def bismarck_no_fuel(state):
    state.F[0] = 0.0


@given("no British ships have taken any damage")
def british_undamaged(state):
    for i in range(1, state.B + 1):
        state.D[i] = 0.0


@given("no British ships have been sunk")
def british_alive(state):
    for i in range(1, state.B + 1):
        state.D[i] = 0.0


@given(parsers.parse("ship {idx:d} has {dmg:d} damage out of {hull:d} hull"))
def ship_damage(state, idx, dmg, hull):
    state.D[idx] = float(dmg)
    state.P[idx] = float(hull)


@given(parsers.parse("ship {idx:d} has damage equal to or exceeding its hull"))
def ship_sunk_given(state, idx):
    state.D[idx] = state.P[idx]


@given(parsers.parse("German score is {v1:d} and British score is {v2:d}"))
def set_scores(state, v1, v2):
    state.V1 = float(v1)
    state.V2 = float(v2)


@given(parsers.parse("pre-set German score is {v1:d}"))
def preset_german_score(state, v1):
    state.V1 = float(v1)


@when(parsers.parse("game over is triggered with reason {reason}"), target_fixture="game_over_output")
def trigger_game_over(state, reason):
    from nacr import game_over
    buf = io.StringIO()
    with patch("display.clear"), patch("builtins.print", side_effect=lambda *a, **kw: buf.write(" ".join(str(x) for x in a) + "\n")):
        game_over(state, reason)
    return buf.getvalue()


@then(parsers.parse("British points equal {expected:d}"))
def check_british_points(state, expected):
    assert int(state.V2) == expected


@then(parsers.parse("German points equal {expected:d}"))
def check_german_points(state, expected):
    assert int(state.V1) == expected


@then("German points are 0")
def german_zero(state):
    assert state.V1 == 0.0


@then("German points include partial credit from ship 1's damage")
def german_partial(state):
    # ship 1: 40 dmg / 80 hull → 40^2/80/2 = 10 points
    expected = 40 ** 2 / 80 / 2.0
    assert abs(state.V1 - expected) < 1e-9


@then(parsers.parse('the output includes "{label}"'))
def output_includes(game_over_output, label):
    assert label.lower() in game_over_output.lower()
