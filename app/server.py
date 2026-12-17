from concurrent import futures
from datetime import datetime, timezone
import time

import grpc

from app import delivery_pb2, delivery_pb2_grpc
from app.store import (
    InvalidTransitionError,
    NotFoundError,
    OrderRecord,
    OrderStore,
    ValidationError,
)


def _to_proto_order(record: OrderRecord) -> delivery_pb2.Order:
    return delivery_pb2.Order(
        order_id=record.order_id,
        customer_name=record.customer_name,
        pickup_address=record.pickup_address,
        dropoff_address=record.dropoff_address,
        items=record.items,
        status=record.status,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


class DeliveryServiceServicer(delivery_pb2_grpc.DeliveryServiceServicer):
    """gRPC implementation of DeliveryService."""

    def __init__(self, store: OrderStore | None = None) -> None:
        self.store = store or OrderStore()

    def CreateOrder(self, request, context):
        try:
            record = self.store.create_order(
                customer_name=request.customer_name,
                pickup_address=request.pickup_address,
                dropoff_address=request.dropoff_address,
                items=list(request.items),
            )
            return delivery_pb2.OrderResponse(order=_to_proto_order(record))
        except ValidationError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))

    def GetOrder(self, request, context):
        try:
            record = self.store.get_order(request.order_id)
            return delivery_pb2.OrderResponse(order=_to_proto_order(record))
        except ValidationError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except NotFoundError as exc:
            context.abort(grpc.StatusCode.NOT_FOUND, str(exc))

    def UpdateOrderStatus(self, request, context):
        try:
            record = self.store.update_status(request.order_id, request.new_status)
            return delivery_pb2.OrderResponse(order=_to_proto_order(record))
        except ValidationError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except NotFoundError as exc:
            context.abort(grpc.StatusCode.NOT_FOUND, str(exc))
        except InvalidTransitionError as exc:
            context.abort(grpc.StatusCode.FAILED_PRECONDITION, str(exc))

    def ListOrders(self, request, context):
        records = self.store.list_orders(status_filter=request.status_filter)
        return delivery_pb2.ListOrdersResponse(
            orders=[_to_proto_order(r) for r in records]
        )

    def TrackOrder(self, request, context):
        try:
            record = self.store.get_order(request.order_id)
        except ValidationError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except NotFoundError as exc:
            context.abort(grpc.StatusCode.NOT_FOUND, str(exc))

        # Stream current status followed by simulated delivery milestones
        stages = [
            (record.status, "Current order status"),
            (delivery_pb2.PICKED_UP, "Courier picked up the order"),
            (delivery_pb2.IN_TRANSIT, "Courier is on the way"),
            (delivery_pb2.DELIVERED, "Order delivered to customer"),
        ]
        for status, msg in stages:
            if not context.is_active():
                break
            yield delivery_pb2.OrderStatusUpdate(
                order_id=record.order_id,
                status=status,
                message=msg,
                timestamp=datetime.now(timezone.utc).isoformat(),
            )
            time.sleep(0.05)


def serve(port: int = 50051) -> grpc.Server:
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    delivery_pb2_grpc.add_DeliveryServiceServicer_to_server(
        DeliveryServiceServicer(), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    return server


if __name__ == "__main__":
    srv = serve(50051)
    print("DeliveryService gRPC server listening on localhost:50051")
    srv.wait_for_termination()
