import grpc

from tests.proto import delivery_pb2, delivery_pb2_grpc


class DeliveryServicePage:
    """Page/Service Object encapsulating gRPC calls to DeliveryService."""

    def __init__(self, channel: grpc.Channel) -> None:
        self._stub = delivery_pb2_grpc.DeliveryServiceStub(channel)

    @staticmethod
    def status_value(status_name: str) -> int:
        return delivery_pb2.OrderStatus.Value(status_name)

    def create_order(
        self,
        customer_name: str,
        pickup_address: str,
        dropoff_address: str,
        items: list[str],
    ):
        request = delivery_pb2.CreateOrderRequest(
            customer_name=customer_name,
            pickup_address=pickup_address,
            dropoff_address=dropoff_address,
            items=items,
        )
        return self._stub.CreateOrder(request)

    def get_order(self, order_id: str):
        return self._stub.GetOrder(delivery_pb2.GetOrderRequest(order_id=order_id))

    def update_order_status(self, order_id: str, status_name: str):
        return self._stub.UpdateOrderStatus(
            delivery_pb2.UpdateOrderStatusRequest(
                order_id=order_id,
                new_status=self.status_value(status_name),
            )
        )

    def list_orders(self, status_name: str | None = None):
        if status_name is None:
            request = delivery_pb2.ListOrdersRequest()
        else:
            request = delivery_pb2.ListOrdersRequest(
                status_filter=self.status_value(status_name)
            )
        return self._stub.ListOrders(request)

    def track_order(self, order_id: str) -> list:
        stream = self._stub.TrackOrder(delivery_pb2.TrackOrderRequest(order_id=order_id))
        return list(stream)
