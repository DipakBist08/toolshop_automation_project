import pytest

from config.settings import settings


@pytest.fixture(scope="session")
def base_url():
    return settings.base_url


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    """Run P1 tests first, then P2, then P3. Tests with no priority run last."""

    def priority(item):
        for number in (1, 2, 3):
            if item.get_closest_marker(f"p{number}"):
                return number
        return 4

    items.sort(key=priority)
