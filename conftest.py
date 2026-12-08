import pytest
import typing

def pytest_addoption(parser: pytest.Parser):

    parser.addoption(
        "--runslow",
        action="store_true",
        default=False,
        help="run slow tests"
    )

def pytest_collection_modifyitems(config: pytest.Config, items: typing.List[pytest.Item]):

    if config.getoption("--runslow"): return

    skip_slow = pytest.mark.skip(reason="need --runslow option to run")

    for item in items:

        if "slow" in item.keywords:

            item.add_marker(skip_slow)
