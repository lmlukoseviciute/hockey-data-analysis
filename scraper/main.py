"""Run with python -m scraper.main; re-use --run-id for a retry."""

import argparse
import asyncio
import json
import subprocess
import uuid
from scraper.fetch import scrape
from scraper.load import ROOT, connect, initialize, load_batch


def run(run_id=None, fixture=None):
    run_id = uuid.UUID(str(run_id)) if run_id else uuid.uuid4()
    with connect() as conn:
        initialize(conn)
        # Session lock also protects manual runs from colliding with Airflow runs.
        if not conn.execute("SELECT pg_try_advisory_lock(756231)").fetchone()[0]:
            raise RuntimeError("Another hockey pipeline is running")
        conn.execute(
            """INSERT INTO ops.pipeline_runs(run_id) VALUES(%s)
                     ON CONFLICT(run_id) DO UPDATE SET pipeline_status='running',
                     ingestion_status='running', error_message=NULL, finished_at=NULL""",
            (run_id,),
        )
        conn.commit()
        try:
            if fixture:
                from scraper.parse import parse_page

                records, pages = parse_page(fixture.read_text(), "fixture://hockey"), 1
            else:
                records, pages = asyncio.run(scrape())
            load_batch(conn, run_id, records, pages)
            subprocess.run(
                [
                    "dbt",
                    "build",
                    "--project-dir",
                    str(ROOT / "dbt"),
                    "--profiles-dir",
                    str(ROOT / "dbt"),
                    "--vars",
                    json.dumps({"run_id": str(run_id)}),
                ],
                cwd=ROOT,
                check=True,
            )
            conn.execute(
                "UPDATE ops.pipeline_runs SET pipeline_status='succeeded', finished_at=now() WHERE run_id=%s",
                (run_id,),
            )
            conn.commit()
            print(f"Pipeline {run_id}: {len(records)} rows from {pages} pages")
            return str(run_id)
        except Exception as exc:
            conn.rollback()
            conn.execute(
                """UPDATE ops.pipeline_runs SET pipeline_status='failed', finished_at=now(),
                ingestion_status=CASE WHEN ingestion_status='running' THEN 'failed' ELSE ingestion_status END,
                error_message=%s WHERE run_id=%s""",
                (type(exc).__name__ + ": pipeline failed; see task logs", run_id),
            )
            conn.commit()
            raise
        finally:
            conn.execute("SELECT pg_advisory_unlock(756231)")


if __name__ == "__main__":
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id")
    parser.add_argument("--fixture", type=Path, help="Offline test fixture; not a full historical refresh")
    args = parser.parse_args()
    run(args.run_id, args.fixture)
