import os
from pathlib import Path
import psycopg
from psycopg import sql
from scraper.parse import FIELDS

ROOT = Path(__file__).resolve().parents[1]


def connect():
    return psycopg.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        dbname=os.getenv("PGDATABASE", "hockey_analytics"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", ""),
    )


def initialize(conn):
    conn.execute((ROOT / "sql/init_database.sql").read_text())
    conn.commit()


def load_batch(conn, run_id, records, pages):
    if not records or pages < 1:
        raise ValueError("Cannot load an empty batch")
    columns = ["run_id", "source_url", "source_row", *FIELDS.values()]
    statement = sql.SQL("INSERT INTO raw.team_season_records ({}) VALUES ({})").format(
        sql.SQL(",").join(map(sql.Identifier, columns)), sql.SQL(",").join(sql.Placeholder() for _ in columns)
    )
    with conn.transaction():
        conn.execute("DELETE FROM raw.team_season_records WHERE run_id=%s", (run_id,))
        with conn.cursor() as cursor:
            cursor.executemany(
                statement,
                [
                    tuple([run_id, r["source_url"], r["source_row"]] + [r[f] for f in FIELDS.values()])
                    for r in records
                ],
            )
        conn.execute(
            """UPDATE ops.pipeline_runs SET ingestion_status='succeeded',
                        pages_expected=%s, pages_fetched=%s, rows_loaded=%s WHERE run_id=%s""",
            (pages, pages, len(records), run_id),
        )
