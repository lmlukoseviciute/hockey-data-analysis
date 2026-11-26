import os
import uuid
from pathlib import Path
import pytest
from scraper.load import connect, initialize, load_batch
from scraper.parse import parse_page


@pytest.mark.skipif(
    os.getenv("TEST_DATABASE") != "1", reason="Set TEST_DATABASE=1 for PostgreSQL integration"
)
def test_retry_and_transaction_rollback():
    run_id = uuid.uuid4()
    rows = parse_page((Path(__file__).parent / "fixtures/hockey_page.html").read_text(), "fixture://test")
    with connect() as conn:
        initialize(conn)
        conn.execute("INSERT INTO ops.pipeline_runs(run_id) VALUES(%s)", (run_id,))
        conn.commit()
        try:
            load_batch(conn, run_id, rows, 1)
            load_batch(conn, run_id, rows, 1)
            assert (
                conn.execute(
                    "SELECT count(*) FROM raw.team_season_records WHERE run_id=%s", (run_id,)
                ).fetchone()[0]
                == 25
            )
            conn.commit()
            with pytest.raises(Exception):
                load_batch(conn, run_id, rows + [rows[0]], 1)
            assert (
                conn.execute(
                    "SELECT count(*) FROM raw.team_season_records WHERE run_id=%s", (run_id,)
                ).fetchone()[0]
                == 25
            )
        finally:
            conn.rollback()
            conn.execute("DELETE FROM raw.team_season_records WHERE run_id=%s", (run_id,))
            conn.execute("DELETE FROM ops.pipeline_runs WHERE run_id=%s", (run_id,))
            conn.commit()
