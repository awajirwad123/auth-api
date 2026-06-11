@auth @login
Feature: User Authentication

  Background:
    Given the auth-api service is running
    And a user "alice@example.com" exists with password "secureP@ss123" and role "user"

  Scenario: Successful login returns a valid token pair
    When I POST to "/auth/login" with email "alice@example.com" and password "secureP@ss123"
    Then the response status is 200
    And the response contains an "access_token"
    And the response contains a "refresh_token"
    And the "expires_in" value equals 900

  Scenario: Login with wrong password is rejected
    When I POST to "/auth/login" with email "alice@example.com" and password "wrongPass!"
    Then the response status is 401
    And no tokens are returned

  Scenario: Login is rate-limited after 5 failed attempts
    Given I have made 5 failed login attempts from IP "10.0.0.1"
    When I POST to "/auth/login" with email "alice@example.com" and password "wrong"
    Then the response status is 429
    And the response contains message "Too many login attempts"

  @refresh
  Scenario: Refreshing a valid token returns a new token pair
    Given I have a valid refresh token for "alice@example.com"
    When I POST to "/auth/refresh" with the refresh token
    Then the response status is 200
    And a new "access_token" is returned
    And the original refresh token is invalidated

  @logout
  Scenario: Logging out revokes the refresh token
    Given I am logged in as "alice@example.com"
    When I POST to "/auth/logout" with my refresh token
    Then the response status is 204
    And subsequent refresh attempts with the same token return 401
