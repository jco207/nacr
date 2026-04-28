Feature: Game-over scoring and victory determination

  Background:
    Given a fresh game state with 4 British ships

  # ── check_fuel_loss ──────────────────────────────────────────────────────

  Scenario: No fuel loss when Bismarck still has fuel
    Given Bismarck has 3.5 days of fuel
    When fuel loss is checked
    Then no fuel loss reason is returned

  Scenario: Out of fuel in foggy weather triggers FUEL_FOG
    Given Bismarck has 0 days of fuel
    And the weather code is -1
    When fuel loss is checked
    Then the fuel loss reason is FUEL_FOG

  Scenario: Out of fuel during daytime clear weather triggers FUEL_DAY
    Given Bismarck has 0 days of fuel
    And the weather code is 1
    And the hour is 12
    When fuel loss is checked
    Then the fuel loss reason is FUEL_DAY

  Scenario: Out of fuel at night clear weather triggers FUEL_NIGHT
    Given Bismarck has 0 days of fuel
    And the weather code is 1
    And the hour is 22
    When fuel loss is checked
    Then the fuel loss reason is FUEL_NIGHT

  Scenario: Out of fuel at early morning (hour 3) is treated as night
    Given Bismarck has 0 days of fuel
    And the weather code is 1
    And the hour is 3
    When fuel loss is checked
    Then the fuel loss reason is FUEL_NIGHT

  # ── game_over scoring ────────────────────────────────────────────────────

  Scenario: PORT ending — British score is damage-squared / hull + 20
    Given Bismarck has 40 damage out of 100 hull
    And no British ships have taken any damage
    When game over is triggered with reason PORT
    Then British points equal 36
    And German points equal 0

  Scenario: SUNK ending — British score is 200
    Given Bismarck has full damage
    And no British ships have taken any damage
    When game over is triggered with reason SUNK
    Then British points equal 200

  Scenario: FUEL_FOG ending — British score is 200
    Given Bismarck is out of fuel
    And no British ships have taken any damage
    When game over is triggered with reason FUEL_FOG
    Then British points equal 200

  Scenario: Surviving damaged British ships add to German score
    Given no British ships have been sunk
    And ship 1 has 40 damage out of 80 hull
    When game over is triggered with reason SUNK
    Then German points include partial credit from ship 1's damage

  Scenario: Sunk British ships do not add to German score
    Given ship 1 has damage equal to or exceeding its hull
    When game over is triggered with reason SUNK
    Then German points are 0

  # ── victory margin ───────────────────────────────────────────────────────
  # PORT with zero Bismarck damage gives V2 = 0^2/100 + 20 = 20.
  # Pre-setting V1 on state (representing accumulated ship-kill score) then
  # drives the ratio that determines the margin label.

  Scenario Outline: Victory margin is determined by score ratio
    Given Bismarck has 0 damage out of 100 hull
    And no British ships have taken any damage
    And pre-set German score is <v1>
    When game over is triggered with reason PORT
    Then the output includes "<expected_label>"

    Examples:
      | v1  | expected_label          |
      | 150 | German major victory    |
      | 35  | German minor victory    |
      | 22  | German marginal victory |
      | 5   | British major victory   |
      | 10  | British minor victory   |
      | 18  | British marginal victory|
