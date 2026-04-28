Feature: Ship movement and speed

  Background:
    Given a fresh game state with 4 British ships

  # ── effective_speed ──────────────────────────────────────────────────────

  Scenario: Full-health ship travels at full speed
    Given Bismarck has 0 damage out of 100 hull and 7 days of fuel
    When effective speed is calculated for Bismarck
    Then the effective speed equals her base speed of 30.1 knots

  Scenario: Completely destroyed ship has zero speed
    Given Bismarck has 100 damage out of 100 hull and 7 days of fuel
    When effective speed is calculated for Bismarck
    Then the effective speed is 0.0

  Scenario: Ship with no fuel has zero speed
    Given Bismarck has 0 damage out of 100 hull and 0 days of fuel
    When effective speed is calculated for Bismarck
    Then the effective speed is 0.0

  Scenario: Half-damaged ship travels at reduced speed
    Given Bismarck has 50 damage out of 100 hull and 7 days of fuel
    When effective speed is calculated for Bismarck
    Then the effective speed is 75% of her base speed

  # ── advance_time ──────────────────────────────────────────────────────────

  Scenario: Time advances within the same hour
    Given the clock shows 10:20 with a 30-minute turn
    When time advances with no random component
    Then the clock shows 10:50 on the same day

  Scenario: Minutes roll over into the next hour
    Given the clock shows 10:50 with a 30-minute turn
    When time advances with no random component
    Then the clock shows 11:20

  Scenario: Hours roll over into the next day
    Given the clock shows 23:50 with a 30-minute turn
    When time advances with no random component
    Then the clock shows 00:20 and the day has incremented by 1

  Scenario: advance_time returns the elapsed minutes
    Given the clock shows 10:00 with a 30-minute turn
    When time advances with no random component
    Then the returned dt is 30

  # ── move_ships ────────────────────────────────────────────────────────────

  Scenario: Ship moving north stays in bounds
    Given Bismarck is at position 6.0, 6.0 heading north with speed 30 knots
    When ships move for 30 minutes
    Then Bismarck has not escaped to port
    And Bismarck's Y coordinate has decreased

  Scenario: Ship bounces off the top wall
    Given Bismarck is at position 6.0, 1.0 heading north with speed 30 knots
    When ships move for 120 minutes
    Then Bismarck has not escaped to port
    And Bismarck's Y coordinate is at least 0.5

  Scenario: Bismarck escapes to port when exiting right wall at a port row
    Given Bismarck is at position 12.0, 7.0 heading east with speed 30 knots
    When ships move for 120 minutes
    Then Bismarck has escaped to port

  Scenario: Bismarck bounces off right wall when not at a port row
    Given Bismarck is at position 12.0, 5.0 heading east with speed 30 knots
    When ships move for 120 minutes
    Then Bismarck has not escaped to port
