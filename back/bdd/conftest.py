"""Fixtures shared by every browser scenario."""

from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest
from playwright.sync_api import Page, expect

from bdd.fixtures.front import *  # noqa: F403
from bdd.fixtures.visual_regression import *  # noqa: F403

# Labeling prints created_date from Django. The date picker paints "today"
# from the browser clock. Both stay on this instant.
FIXED_INSTANT = datetime(2024, 1, 17, 15, 6, tzinfo=timezone.utc)
_FIXED_EPOCH_MS = int(FIXED_INSTANT.timestamp() * 1000)
_BROWSER_CLOCK = f"""
(() => {{
  const fixed = {_FIXED_EPOCH_MS};
  const RealDate = Date;
  function FixedDate(...args) {{
    if (args.length === 0) {{
      return new RealDate(fixed);
    }}
    return new RealDate(...args);
  }}
  FixedDate.prototype = RealDate.prototype;
  FixedDate.now = () => fixed;
  FixedDate.parse = RealDate.parse;
  FixedDate.UTC = RealDate.UTC;
  window.Date = FixedDate;
}})();
"""


def pytest_addoption(parser):
    parser.addoption(
        "--update-snapshots",
        action="store_true",
        default=False,
        help="Rewrite the Playwright screenshots under bdd/__snapshots__.",
    )


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Chromium's sandbox is blocked by Docker's default seccomp profile."""
    args = list(browser_type_launch_args.get("args", []))
    if Path("/.dockerenv").exists() and "--no-sandbox" not in args:
        args.append("--no-sandbox")
    return {**browser_type_launch_args, "args": args}


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Desktop viewport used by the functional scenarios and the snapshots."""
    return {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 720},
        "timezone_id": "UTC",
    }


@pytest.fixture(autouse=True)
def frozen_clock(request):
    """Keep API timestamps identical across visual runs."""
    if request.node.get_closest_marker("visual") is None:
        yield
        return
    with patch("django.utils.timezone.now", return_value=FIXED_INSTANT):
        yield


@pytest.fixture(autouse=True)
def frozen_browser_clock(request, page: Page):
    """Keep the date picker on the same day without freezing Vue timers."""
    if request.node.get_closest_marker("visual") is None:
        return
    page.add_init_script(_BROWSER_CLOCK)


@pytest.fixture(autouse=True)
def expect_timeout():
    expect.set_options(timeout=15_000)


@pytest.fixture
def seeded():
    """Objects created by the scenario, shared with later steps."""
    return {}
