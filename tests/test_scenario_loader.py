"""Load BDD scenarios from tests/features for pytest discovery."""

from pytest_bdd import scenarios

scenarios("features")
