Feature: gRPC Error Handling

  Scenario: Fetching a non-existent order returns NOT_FOUND
    When I fetch an order with ID "non-existent-id"
    Then the gRPC call should fail with status "NOT_FOUND"

  Scenario: Creating an order with no items returns INVALID_ARGUMENT
    Given a customer "Frank" with no items from "123 Main St" to "456 Oak Ave"
    When I attempt to submit the order via gRPC
    Then the gRPC call should fail with status "INVALID_ARGUMENT"

  Scenario: Cancelling an already delivered order returns FAILED_PRECONDITION
    Given an existing order for "Grace" with items "Tacos"
    And the order has been delivered
    When I attempt to update the order status to "CANCELLED"
    Then the gRPC call should fail with status "FAILED_PRECONDITION"
