import os
from pathlib import Path
import pytest


@pytest.mark.skipif(os.getenv("DASHBOARD_TEST") != "1", reason="Requires built analytical tables")
def test_dashboard_renders():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(Path(__file__).parents[1] / "dashboards/app.py")).run(timeout=30)
    assert not app.exception
    assert len(app.metric) == 4
    assert len(app.tabs) == 3
