import os
import subprocess
import sys

import allure
import grpc
import pytest

from tests.pages import DeliveryServicePage

pytest_plugins = [
    "tests.steps.test_orders_steps",
    "tests.steps.test_delivery_tracking_steps",
    "tests.steps.test_error_handling_steps",
]


@pytest.fixture
def delivery_page():
    """Connect to GRPC_TARGET or launch the server as a black-box subprocess."""
    target = os.environ.get("GRPC_TARGET")
    proc = None

    if not target:
        proc = subprocess.Popen(
            [sys.executable, "-m", "app.server"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        target = "localhost:50051"

    channel = grpc.insecure_channel(target)
    try:
        grpc.channel_ready_future(channel).result(timeout=5)
        yield DeliveryServicePage(channel)
    finally:
        channel.close()
        if proc is not None:
            proc.terminate()
            proc.wait(timeout=5)


@pytest.fixture
def ctx():
    """Mutable dictionary for sharing state between BDD steps."""
    return {}


def pytest_bdd_before_step(request, feature, scenario, step, step_func):
    """Start an Allure step for each Gherkin BDD step."""
    step._allure_ctx = allure.step(f"{step.keyword} {step.name}")
    step._allure_ctx.__enter__()


def pytest_bdd_after_step(request, feature, scenario, step, step_func, step_func_args):
    """Close the Allure step on success."""
    ctx_mgr = getattr(step, "_allure_ctx", None)
    if ctx_mgr is not None:
        ctx_mgr.__exit__(None, None, None)


def pytest_bdd_step_error(request, feature, scenario, step, step_func, step_func_args, exception):
    """Close the Allure step with failure details on error."""
    ctx_mgr = getattr(step, "_allure_ctx", None)
    if ctx_mgr is not None:
        ctx_mgr.__exit__(type(exception), exception, exception.__traceback__)
