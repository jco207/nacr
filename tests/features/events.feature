Feature: Game events — visibility, detection, convoys, weather, shadow, Swordfish

  Background:
    Given a fresh game state with 4 British ships

  # ── visibility_range ──────────────────────────────────────────────────────

  Scenario Outline: Visibility range depends on weather and time of day
    Given the weather code is <ww> and the hour is <hour>
    When visibility range is calculated
    Then the range is <expected_range>

    Examples:
      | ww | hour | expected_range |
      | 1  | 12   | 10000          |
      | 0  | 12   | 2500           |
      | -1 | 12   | 100            |
      | 1  | 22   | 2500           |
      | 0  | 22   | 100            |
      | -1 | 22   | 1              |
      | 1  | 3    | 2500           |
      | -1 | 3    | 1              |

  # ── update_visibility ────────────────────────────────────────────────────

  Scenario: Bismarck is always visible to the player
    Given any weather and hour
    When visibility is updated
    Then Bismarck's own visible flag is True

  Scenario: A ship right next to Bismarck is visible in clear weather
    Given the weather code is 1 and the hour is 12
    And ship 1 is at position 6.0, 6.0
    And Bismarck is at position 6.1, 6.0
    When visibility is updated
    Then ship 1 is visible

  Scenario: A ship far away is not visible in fog
    Given the weather code is -1 and the hour is 12
    And ship 1 is at position 1.0, 1.0
    And Bismarck is at position 12.0, 12.0
    When visibility is updated
    Then ship 1 is not visible

  # ── detection_check ──────────────────────────────────────────────────────

  Scenario: No detection when all ships are far away
    Given the weather code is 0 and the hour is 12
    And all British ships are at position 12.0, 12.0
    And Bismarck is at position 1.0, 1.0
    When detection is checked
    Then no detection messages are returned
    And combat is not triggered

  Scenario: Sunk ships do not detect Bismarck
    Given ship 1 has damage equal to its hull
    And ship 1 is at position 6.0, 6.0
    And Bismarck is at position 6.1, 6.0
    When detection is checked
    Then no detection messages are returned

  # ── convoy_events ────────────────────────────────────────────────────────

  Scenario: Convoy drifts west each turn
    Given convoy 0 is at column 6.0
    When convoy events run for 60 minutes
    Then convoy 0's X position is less than 6.0

  Scenario: Bismarck intercepting a convoy scores points and scatters it
    Given convoy 0 is at position X=6.1, Y=6.0
    And Bismarck is at position 6.0, 6.0
    And the weather code is 1 and the hour is 12
    When convoy events run for 1 minutes
    Then an interception message is returned
    And German score has increased by 25
    And convoy 0 is marked scattered

  # ── weather_update ───────────────────────────────────────────────────────

  Scenario: Weather stays within bounds after many updates
    Given the weather code is 0
    When weather is updated 100 times
    Then the weather code is between -1 and 2 inclusive

  # ── shadow_update ────────────────────────────────────────────────────────

  Scenario: Shadow counter is not decremented when already at -1
    Given the shadow counter is -1
    When shadow is updated
    Then the shadow counter is still -1

  Scenario: Shadow counter decrements from a positive value
    Given the shadow counter is 5
    And the weather code is -1
    When shadow is updated
    Then the shadow counter is 4

  # ── swordfish_attack ─────────────────────────────────────────────────────

  Scenario: No Swordfish attack at night
    Given it is night (hour is 22)
    And the shadow counter is 10
    When Swordfish attack is checked
    Then no attack occurs

  Scenario: No Swordfish attack when shadow counter is below 2
    Given it is day (hour is 12)
    And the shadow counter is 1
    When Swordfish attack is checked
    Then no attack occurs

  Scenario: No Swordfish attack when carrier is sunk
    Given it is day (hour is 12)
    And the shadow counter is 5
    And all carriers have damage equal to their hull
    When Swordfish attack is checked
    Then no attack occurs
