# grpc-delivery-qa

Black-box BDD QA test suite for the gRPC `DeliveryService`, built with `pytest`, `pytest-bdd`, and a Page Object Model (POM) client layer.

## Tech Stack

- **Language**: Python 3.10+
- **Package Manager**: [uv](https://github.com/astral-sh/uv)
- **RPC & Serialization**: `grpcio`, `grpcio-tools` (Protocol Buffers)
- **Test Framework**: `pytest`, `pytest-bdd` (Gherkin BDD)
- **Reporting**: `allure-pytest`, `pytest-html`

## Project Structure

```text
.
├── tests/
│   ├── conftest.py                  # Black-box gRPC channel & server fixtures
│   ├── test_scenario_loader.py      # pytest-bdd scenario loader
│   ├── features/                    # Gherkin BDD feature files
│   │   ├── orders.feature
│   │   ├── delivery_tracking.feature
│   │   └── error_handling.feature
│   ├── pages/                       # POM service object layer
│   │   └── delivery_service_page.py
│   ├── steps/                       # pytest-bdd step definitions
│   │   ├── test_orders_steps.py
│   │   ├── test_delivery_tracking_steps.py
│   │   └── test_error_handling_steps.py
│   └── proto/                       # Generated test-local protobuf stubs
├── protos/
│   └── delivery.proto               # DeliveryService contract
├── app/                             # System under test (gRPC server)
└── pyproject.toml                   # Project dependencies & pytest config
```

## Setup

Install dependencies with [uv](https://github.com/astral-sh/uv) and generate the test-local protobuf stubs:

```bash
uv sync
uv run python -m grpc_tools.protoc -I protos --python_out=tests/proto --grpc_python_out=tests/proto protos/delivery.proto
```

## Running Tests

Run the full BDD suite (automatically starts `app.server` as an isolated black-box subprocess):

```bash
uv run pytest
```

Run against an already-running `DeliveryService` instance:

```bash
GRPC_TARGET=localhost:50051 uv run pytest
```

Generate an HTML test report:

```bash
uv run pytest --html=report.html
```

View the Allure report (results are automatically written to `allure-results/` on every `pytest` run):

```bash
brew install allure          # if not already installed
allure serve allure-results
```

## Test Coverage

- **Orders** ([orders.feature](tests/features/orders.feature)): Creating orders, fetching by ID, and filtering with `ListOrders`.
- **Delivery Tracking** ([delivery_tracking.feature](tests/features/delivery_tracking.feature)): Status transitions and server-streaming updates via `TrackOrder`.
- **Error Handling** ([error_handling.feature](tests/features/error_handling.feature)): `NOT_FOUND`, `INVALID_ARGUMENT`, and `FAILED_PRECONDITION` gRPC error responses.
