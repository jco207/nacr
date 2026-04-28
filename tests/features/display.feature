Feature: Display helpers — weather label, target matching, heading parsing

  # ── _weather_str ─────────────────────────────────────────────────────────

  Scenario Outline: Weather and time-of-day label combinations
    Given the weather code is <ww> and the hour is <hour>
    When the weather string is formatted
    Then the result is "<expected>"

    Examples:
      | ww | hour | expected    |
      | -1 | 12   | FOGGY DAY   |
      | 0  | 12   | HAZY DAY    |
      | 1  | 12   | CLEAR DAY   |
      | 2  | 12   | CLEAR DAY   |
      | 1  | 22   | CLEAR NIGHT |
      | 0  | 3    | HAZY NIGHT  |
      | -1 | 3    | FOGGY NIGHT |

  # ── prompt_target ────────────────────────────────────────────────────────

  Scenario: Full name matches the correct ship
    Given the British fleet has 4 ships
    When the player targets "Prince of Wales"
    Then ship index 1 is returned

  Scenario: Three-character prefix matches the correct ship
    Given the British fleet has 4 ships
    When the player targets "Pri"
    Then ship index 1 is returned

  Scenario: Prefix is case-insensitive
    Given the British fleet has 4 ships
    When the player targets "pri"
    Then ship index 1 is returned

  Scenario: Empty target input returns no target
    Given the British fleet has 4 ships
    When the player submits an empty target
    Then no target index is returned

  Scenario: Unrecognised name returns no target after one retry
    Given the British fleet has 4 ships
    When the player targets "Yamato" then submits an empty target
    Then no target index is returned

  # ── prompt_heading ───────────────────────────────────────────────────────

  Scenario: Valid bearing is clamped to 0–359
    Given a heading prompt with a 5-second timeout
    When the player sets heading to "270"
    Then the heading returned is 270

  Scenario: Out-of-range value is clamped to 359
    Given a heading prompt with a 5-second timeout
    When the player sets heading to "400"
    Then the heading returned is 359

  Scenario: Non-numeric input returns None
    Given a heading prompt with a 5-second timeout
    When the player sets heading to "north"
    Then no heading is returned

  Scenario: Empty heading input holds current course
    Given a heading prompt with a 5-second timeout
    When the player submits an empty heading
    Then no heading is returned
