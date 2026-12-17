from pytest_bdd import parsers, then, when


@when(parsers.parse('I update the order status to "{status_name}"'))
def update_order_status(delivery_page, ctx, status_name):
    resp = delivery_page.update_order_status(ctx["order"].order_id, status_name)
    ctx["order"] = resp.order


@when("I subscribe to TrackOrder for that order")
def subscribe_track_order(delivery_page, ctx):
    ctx["updates"] = delivery_page.track_order(ctx["order"].order_id)


@then(parsers.parse('the order status should be "{status_name}"'))
def verify_order_status(delivery_page, ctx, status_name):
    assert ctx["order"].status == delivery_page.status_value(status_name)


@then(parsers.parse('I should receive {count:d} status updates ending with "{status_name}"'))
def verify_stream_updates(delivery_page, ctx, count, status_name):
    updates = ctx["updates"]
    assert len(updates) == count
    assert updates[-1].status == delivery_page.status_value(status_name)
