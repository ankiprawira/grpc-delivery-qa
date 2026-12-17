Feature: Delivery Status Tracking

  Scenario: Full delivery lifecycle from PENDING to DELIVERED
    Given an existing order for "Dave" with items "Pad Thai, Iced Tea"
    When I update the order status to "PICKED_UP"
    And I update the order status to "IN_TRANSIT"
    And I update the order status to "DELIVERED"
    Then the order status should be "DELIVERED"

  Scenario: Stream real-time order tracking updates
    Given an existing order for "Eve" with items "Ramen"
    When I subscribe to TrackOrder for that order
    Then I should receive 4 status updates ending with "DELIVERED"
