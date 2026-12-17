from pytest_bdd import given, parsers, then, when


@given(
    parsers.parse('a customer "{name}" ordering "{items}" from "{pickup}" to "{dropoff}"')
)
def prepare_order_request(ctx, name, items, pickup, dropoff):
    ctx["order_payload"] = {
        "customer_name": name,
        "pickup_address": pickup,
        "dropoff_address": dropoff,
        "items": [i.strip() for i in items.split(",") if i.strip()],
    }


@given(parsers.parse('an existing order for "{name}" with items "{items}"'))
def create_existing_order(delivery_page, ctx, name, items):
    resp = delivery_page.create_order(
        customer_name=name,
        pickup_address="123 Main St",
        dropoff_address="456 Oak Ave",
        items=[i.strip() for i in items.split(",") if i.strip()],
    )
    ctx.setdefault("orders", {})[name] = resp.order
    ctx["order"] = resp.order


@when("the order is submitted via gRPC")
def submit_order(delivery_page, ctx):
    ctx["response"] = delivery_page.create_order(**ctx["order_payload"])


@when(parsers.parse('I update "{name}"\'s order status to "{status_name}"'))
def update_named_order_status(delivery_page, ctx, name, status_name):
    order = ctx["orders"][name]
    delivery_page.update_order_status(order.order_id, status_name)


@when(parsers.parse('I list orders with status filter "{status_name}"'))
def list_orders_with_filter(delivery_page, ctx, status_name):
    ctx["list_response"] = delivery_page.list_orders(status_name)


@then(parsers.parse('the order should be created with status "{status_name}"'))
def verify_created_status(delivery_page, ctx, status_name):
    assert ctx["response"].order.order_id
    assert ctx["response"].order.status == delivery_page.status_value(status_name)


@then(parsers.parse('fetching the order by ID should return customer "{name}"'))
def verify_fetched_order(delivery_page, ctx, name):
    order_id = ctx["response"].order.order_id
    fetched = delivery_page.get_order(order_id)
    assert fetched.order.customer_name == name


@then(parsers.parse('the list should contain {count:d} order for "{name}"'))
def verify_filtered_list(ctx, count, name):
    orders = ctx["list_response"].orders
    assert len(orders) == count
    assert orders[0].customer_name == name
