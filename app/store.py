from dataclasses import dataclass, field
from datetime import datetime, timezone
import threading
import uuid


class ValidationError(ValueError):
    """Raised when input data is invalid."""


class NotFoundError(LookupError):
    """Raised when an order cannot be found."""


class InvalidTransitionError(RuntimeError):
    """Raised when an order status transition is not allowed."""


# Allowed status transitions using proto enum integer values:
# PENDING=1, PICKED_UP=2, IN_TRANSIT=3, DELIVERED=4, CANCELLED=5
ALLOWED_TRANSITIONS: dict[int, set[int]] = {
    1: {2, 5},  # PENDING -> PICKED_UP or CANCELLED
    2: {3, 5},  # PICKED_UP -> IN_TRANSIT or CANCELLED
    3: {4, 5},  # IN_TRANSIT -> DELIVERED or CANCELLED
    4: set(),   # DELIVERED -> terminal
    5: set(),   # CANCELLED -> terminal
}


@dataclass
class OrderRecord:
    order_id: str
    customer_name: str
    pickup_address: str
    dropoff_address: str
    items: list[str]
    status: int
    created_at: str
    updated_at: str


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class OrderStore:
    """Thread-safe in-memory store for delivery orders."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._orders: dict[str, OrderRecord] = {}

    def create_order(
        self,
        customer_name: str,
        pickup_address: str,
        dropoff_address: str,
        items: list[str],
    ) -> OrderRecord:
        if not customer_name.strip():
            raise ValidationError("customer_name is required")
        if not pickup_address.strip():
            raise ValidationError("pickup_address is required")
        if not dropoff_address.strip():
            raise ValidationError("dropoff_address is required")
        cleaned_items = [item.strip() for item in items if item.strip()]
        if not cleaned_items:
            raise ValidationError("at least one item is required")

        now = _now_iso()
        record = OrderRecord(
            order_id=str(uuid.uuid4()),
            customer_name=customer_name.strip(),
            pickup_address=pickup_address.strip(),
            dropoff_address=dropoff_address.strip(),
            items=cleaned_items,
            status=1,  # PENDING
            created_at=now,
            updated_at=now,
        )
        with self._lock:
            self._orders[record.order_id] = record
        return record

    def get_order(self, order_id: str) -> OrderRecord:
        if not order_id.strip():
            raise ValidationError("order_id is required")
        with self._lock:
            record = self._orders.get(order_id)
        if record is None:
            raise NotFoundError(f"Order '{order_id}' not found")
        return record

    def update_status(self, order_id: str, new_status: int) -> OrderRecord:
        if not order_id.strip():
            raise ValidationError("order_id is required")
        if new_status not in ALLOWED_TRANSITIONS:
            raise ValidationError(f"Invalid status value: {new_status}")

        with self._lock:
            record = self._orders.get(order_id)
            if record is None:
                raise NotFoundError(f"Order '{order_id}' not found")
            allowed = ALLOWED_TRANSITIONS.get(record.status, set())
            if new_status not in allowed:
                raise InvalidTransitionError(
                    f"Cannot transition order '{order_id}' from {record.status} to {new_status}"
                )
            record.status = new_status
            record.updated_at = _now_iso()
            return record

    def list_orders(self, status_filter: int = 0) -> list[OrderRecord]:
        with self._lock:
            orders = list(self._orders.values())
        if status_filter:
            return [o for o in orders if o.status == status_filter]
        return orders
