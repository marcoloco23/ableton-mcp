"""Every test starts with no browser index: the index is kept for a Live session, a test's fake browser is not."""
import pytest

from fake_live import live


@pytest.fixture(autouse=True)
def _fresh_browser_index():
    live._INDEX.clear()
    yield
    live._INDEX.clear()
