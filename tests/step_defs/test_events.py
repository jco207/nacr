"""
Step definitions for features/events.feature
"""
import random
import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from unittest.mock import patch

scenarios("../features/events.feature")


@pytest.fixture
def ctx():
    return {}


# ── Background ────────────────────────────────────────────────────────────────

@given("a fresh game state with 4 British ships", target_fixture="state")
def fresh_state():
    random.seed(0)
    from nacr import GameState
    return GameState(4)


# ── Shared weather / time setup ───────────────────────────────────────────────

@given(parsers.parse("the weather code is {ww:d} and the hour is {hour:d}"))
def set_weather_and_hour(state, ww, hour):
    state.WW = ww
    state.T1 = hour


@given("any weather and hour")
def any_weather(state):
    state.WW = 0
    state.T1 = 12


# ── visibility_range ──────────────────────────────────────────────────────────

@when("visibility range is calculated", target_fixture="vis_range")
def calc_vis(state):
    from events import visibility_range
    return visibility_range(state)


@then(parsers.parse("the range is {expected:d}"))
def check_range(vis_range, expected):
    assert vis_range == expected


# ── update_visibility ─────────────────────────────────────────────────────────

@given(parsers.parse("ship {idx:d} is at position {x:g}, {y:g}"))
def ship_position(state, idx, x, y):
    state.X[idx] = x
    state.Y[idx] = y


@given(parsers.parse("Bismarck is at position {x:g}, {y:g}"))
def bismarck_position(state, x, y):
    state.X[0] = x
    state.Y[0] = y


@when("visibility is updated")
def update_vis(state):
    from events import update_visibility
    update_visibility(state)


@then("Bismarck's own visible flag is True")
def bismarck_visible(state):
    assert state.SI[0] is True


@then(parsers.parse("ship {idx:d} is visible"))
def ship_is_visible(state, idx):
    assert state.SI[idx] is True


@then(parsers.parse("ship {idx:d} is not visible"))
def ship_not_visible(state, idx):
    assert state.SI[idx] is False


# ── detection_check ───────────────────────────────────────────────────────────

@given(parsers.parse("all British ships are at position {x:g}, {y:g}"))
def all_british_far(state, x, y):
    for i in range(1, state.B + 1):
        state.X[i] = x
        state.Y[i] = y


@given(parsers.parse("ship {idx:d} has damage equal to its hull"))
def ship_sunk(state, idx):
    state.D[idx] = state.P[idx]


@when("detection is checked", target_fixture="detection_result")
def check_detection(state):
    from events import detection_check
    return detection_check(state)


@then("no detection messages are returned")
def no_det_messages(detection_result):
    messages, _ = detection_result
    assert messages == []


@then("combat is not triggered")
def no_combat(detection_result):
    _, combat = detection_result
    assert combat is False


# ── convoy_events ─────────────────────────────────────────────────────────────

@given(parsers.parse("convoy {idx:d} is at column {x:g}"))
def convoy_col(state, idx, x):
    state.C2[idx] = x


@given(parsers.parse("convoy {idx:d} is at position X={x:g}, Y={y:g}"))
def convoy_pos(state, idx, x, y):
    state.C2[idx] = x
    state.C1[idx] = y


@when(parsers.parse("convoy events run for {minutes:d} minutes"), target_fixture="convoy_msgs")
def run_convoy(state, minutes):
    from events import convoy_events
    # Suppress spy-report randomness
    with patch("events.random.random", return_value=0.5):
        return convoy_events(state, minutes)


@then(parsers.parse("convoy {idx:d}'s X position is less than {x:g}"))
def convoy_moved_west(state, idx, x):
    assert state.C2[idx] < x


@then("an interception message is returned")
def interception_msg(convoy_msgs):
    assert any("convoy" in m.lower() or "intercept" in m.lower() for m in convoy_msgs)


@then("German score has increased by 25")
def german_score_up(state):
    assert state.V1 >= 25


@then(parsers.parse("convoy {idx:d} is marked scattered"))
def convoy_scattered(state, idx):
    assert state.C2[idx] == -9


# ── weather_update ────────────────────────────────────────────────────────────

@given(parsers.parse("the weather code is {ww:d}"))
def weather_code(state, ww):
    state.WW = ww


@when("weather is updated 100 times")
def update_weather_many(state):
    from events import weather_update
    for _ in range(100):
        weather_update(state)


@then(parsers.parse("the weather code is between {lo:d} and {hi:d} inclusive"))
def weather_bounded(state, lo, hi):
    assert lo <= state.WW <= hi


# ── shadow_update ─────────────────────────────────────────────────────────────

@given(parsers.parse("the shadow counter is {s0:d}"))
def shadow_counter(state, s0):
    state.S0 = s0


@when("shadow is updated", target_fixture="shadow_msgs")
def update_shadow(state):
    from events import shadow_update
    # Seed so shadow decay doesn't fire unexpectedly
    with patch("events.random.random", return_value=0.99):
        return shadow_update(state)


@then(parsers.parse("the shadow counter is still {expected:d}"))
def shadow_still(state, expected):
    assert state.S0 == expected


@then(parsers.parse("the shadow counter is {expected:d}"))
def shadow_value(state, expected):
    assert state.S0 == expected


# ── swordfish_attack ──────────────────────────────────────────────────────────

@given(parsers.parse("it is night (hour is {hour:d})"))
def set_night(state, hour):
    state.T1 = hour


@given(parsers.parse("it is day (hour is {hour:d})"))
def set_day(state, hour):
    state.T1 = hour


@given(parsers.parse("the shadow counter is {s0:d}"))
def shadow_val(state, s0):
    state.S0 = s0


@given("all carriers have damage equal to their hull")
def sink_carriers(state):
    from data import SHIP_SPECS
    for i in range(1, state.B + 1):
        if SHIP_SPECS[i][2] == 0:   # G==0 → carrier
            state.D[i] = state.P[i]


@when("Swordfish attack is checked", target_fixture="sword_result")
def check_swordfish(state):
    from events import swordfish_attack
    return swordfish_attack(state)


@then("no attack occurs")
def no_swordfish(sword_result):
    messages, sunk = sword_result
    assert not any("Swordfish" in m for m in messages)
    assert sunk is False
