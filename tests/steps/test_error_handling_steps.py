import grpc
from pytest_bdd import given, parsers, then, when


@given(
    parsers.parse('a customer "{name}" with no items from "{pickup}" to "{dropoff}"')
)
def prepare_invalid_order_request(ctx, name, pickup, dropoff):
    ctx["order_payload"] = {
        "customer_name": name,
        "pickup_address": pickup,
        "dropoff_address": dropoff,
        "items": [],
    }


@given("the order has been delivered")
def deliver_order(delivery_page, ctx):
    order_id = ctx["order"].order_id
    for status_name in ("PICKED_UP", "IN_TRANSIT", "DELIVERED"):
        delivery_page.update_order_status(order_id, status_name)


@when(parsers.parse('I fetch an order with ID "{order_id}"'))
def fetch_order_with_id(delivery_page, ctx, order_id):
    try:
        delivery_page.get_order(order_id)
    except grpc.RpcError as exc:
        ctx["rpc_error"] = exc


@when("I attempt to submit the order via gRPC")
def attempt_create_order(delivery_page, ctx):
    try:
        delivery_page.create_order(**ctx["order_payload"])
    except grpc.RpcError as exc:
        ctx["rpc_error"] = exc


@when(parsers.parse('I attempt to update the order status to "{status_name}"'))
def attempt_update_status(delivery_page, ctx, status_name):
    try:
        delivery_page.update_order_status(ctx["order"].order_id, status_name)
    except grpc.RpcError as exc:
        ctx["rpc_error"] = exc


@then(parsers.parse('the gRPC call should fail with status "{status_name}"'))
def verify_rpc_error_status(ctx, status_name):
    assert "rpc_error" in ctx, "Expected gRPC call to fail, but it succeeded"
    expected_code = getattr(grpc.StatusCode, status_name)
    assert ctx["rpc_error"].code() == expected_code
