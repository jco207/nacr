Feature: Combat resolution

  Background:
    Given a fresh game state with 4 British ships

  # ── _in_range ────────────────────────────────────────────────────────────

  Scenario: Target directly adjacent is within gun range
    Given Bismarck is at position 6.0, 6.0
    And ship 1 is at position 6.1, 6.0
    And the visibility range is 10000
    When in-range is checked for Bismarck shooting ship 1
    Then the target is in range

  Scenario: Target far away is out of gun range
    Given Bismarck is at position 1.0, 1.0
    And ship 1 is at position 8.0, 8.0
    And the visibility range is 10000
    When in-range is checked for Bismarck shooting ship 1
    Then the target is out of range

  Scenario: Target within gun range but beyond visibility
    Given Bismarck is at position 6.0, 6.0
    And ship 1 is at position 6.1, 6.0
    And the visibility range is 1
    When in-range is checked for Bismarck shooting ship 1
    Then the target is out of range

  Scenario: Ship at near-maximum range is still within gun range
    Given Bismarck is at position 6.0, 6.0
    And ship 1 is at position 6.19, 6.0
    And the visibility range is 10000
    When in-range is checked for Bismarck shooting ship 1
    Then the target is in range

  # ── _fire ────────────────────────────────────────────────────────────────

  Scenario: A ship with no turrets cannot fire
    Given Bismarck has 0 turrets
    When Bismarck fires at ship 1
    Then no events are returned

  Scenario: A sunk ship accumulates the BISMARCK_SUNK sentinel
    Given Bismarck is at position 6.0, 6.0
    And ship 1 is at position 6.1, 6.0
    And Bismarck has 1 turret and gun power 1000
    And ship 1 has 1 hull remaining
    And the weather code is 2 and the hour is 12
    And random is seeded to guarantee a hit
    When Bismarck fires at ship 1
    Then a SHIP_SUNK event is returned for ship 1

  Scenario: Bismarck sinking returns BISMARCK_SUNK sentinel
    Given Bismarck is at position 6.0, 6.0
    And ship 1 is at position 6.1, 6.0
    And ship 1 has 4 turrets and gun power 1000
    And Bismarck has 1 hull remaining
    And the weather code is 2 and the hour is 12
    And random is seeded to guarantee a hit
    When ship 1 fires at Bismarck
    Then the BISMARCK_SUNK sentinel is in the events

  # ── run_combat ───────────────────────────────────────────────────────────

  Scenario: run_combat returns None when Bismarck survives
    Given Bismarck is at position 6.0, 6.0 with full health
    And all British ships are far away and undamaged
    When combat runs with no player target
    Then run_combat returns None

  Scenario: run_combat returns BISMARCK_SUNK when Bismarck is destroyed
    Given Bismarck is at position 6.0, 6.0
    And Bismarck has 1 hull remaining
    And ship 1 is at position 6.1, 6.0 with 4 turrets and gun power 1000
    And the weather code is 2 and the hour is 12
    And random is seeded to guarantee a hit
    When combat runs
    Then run_combat returns BISMARCK_SUNK
