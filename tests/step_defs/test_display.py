"""
Step definitions for features/display.feature
"""
import io
import random
import sys
import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from unittest.mock import patch

scenarios("../features/display.feature")


@pytest.fixture
def ctx():
    return {}


# ── Background (display tests don't need GameState for most scenarios) ────────

@given("a fresh game state with 4 British ships", target_fixture="state")
def fresh_state():
    random.seed(0)
    from nacr import GameState
    return GameState(4)


# ── _weather_str steps ────────────────────────────────────────────────────────

@given(parsers.parse("the weather code is {ww:d} and the hour is {hour:d}"))
def set_ww_hour(ctx, ww, hour):
    ctx["ww"] = ww
    ctx["hour"] = hour


@when("the weather string is formatted", target_fixture="weather_str")
def fmt_weather(ctx):
    from display import _weather_str
    return _weather_str(ctx["ww"], ctx["hour"])


@then(parsers.parse('the result is "{expected}"'))
def check_weather_str(weather_str, expected):
    assert weather_str == expected


# ── prompt_target steps ───────────────────────────────────────────────────────

@given(parsers.parse("the British fleet has {n:d} ships"), target_fixture="state")
def british_fleet(n):
    random.seed(0)
    from nacr import GameState
    return GameState(n)


@when(parsers.parse('the player targets "{text}"'), target_fixture="target_idx")
def player_targets(state, text):
    from display import prompt_target
    with patch("builtins.input", return_value=text):
        return prompt_target(state.names, state.B)


@when("the player submits an empty target", target_fixture="target_idx")
def player_empty_target(state):
    from display import prompt_target
    with patch("builtins.input", return_value=""):
        return prompt_target(state.names, state.B)


@when(parsers.parse('the player targets "{first}" then submits an empty target'), target_fixture="target_idx")
def player_targets_then_empty(state, first):
    from display import prompt_target
    responses = iter([first, ""])
    with patch("builtins.input", side_effect=responses):
        return prompt_target(state.names, state.B)


@then(parsers.parse("ship index {idx:d} is returned"))
def check_target_idx(target_idx, idx):
    assert target_idx == idx


@then("no target index is returned")
def no_target(target_idx):
    assert target_idx is None


# ── prompt_heading steps ──────────────────────────────────────────────────────

@given(parsers.parse("a heading prompt with a {timeout:d}-second timeout"), target_fixture="timeout")
def heading_timeout(timeout):
    return timeout


@when(parsers.parse('the player sets heading to "{text}"'), target_fixture="heading_result")
def player_sets_heading(timeout, text):
    from display import prompt_heading
    with patch("display._timed_readline", return_value=text):
        return prompt_heading(timeout)


@when("the player submits an empty heading", target_fixture="heading_result")
def player_empty_heading(timeout):
    from display import prompt_heading
    with patch("display._timed_readline", return_value=""):
        return prompt_heading(timeout)


@then(parsers.parse("the heading returned is {expected:d}"))
def check_heading(heading_result, expected):
    assert heading_result == expected


@then("no heading is returned")
def no_heading(heading_result):
    assert heading_result is None
