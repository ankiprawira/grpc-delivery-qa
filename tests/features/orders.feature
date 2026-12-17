Feature: Delivery Order Management

  Scenario: Create and retrieve a food delivery order
    Given a customer "Alice" ordering "Burger, Fries" from "123 Main St" to "456 Oak Ave"
    When the order is submitted via gRPC
    Then the order should be created with status "PENDING"
    And fetching the order by ID should return customer "Alice"

  Scenario: List orders filtered by status
    Given an existing order for "Bob" with items "Pizza"
    And an existing order for "Carol" with items "Sushi"
    When I update "Carol"'s order status to "PICKED_UP"
    And I list orders with status filter "PICKED_UP"
    Then the list should contain 1 order for "Carol"
