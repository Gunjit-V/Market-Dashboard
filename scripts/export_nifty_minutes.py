"""Export Nifty 50 spot candles for the coverage audit using the project database."""

import gzip
import os
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile

from db.connection import ConnectionManager


def main():
    destination = Path("data/nifty_50_1m.csv.gz")
    temporary = None
    try:
        with closing(ConnectionManager().get_connection()) as conn:
            conn.set_session(readonly=True, isolation_level="REPEATABLE READ")
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id FROM instruments WHERE upper(symbol) = 'NIFTY 50' "
                    "AND exchange = 'NSE' AND instrument_type = 'AMXIDX'"
                )
                ids = cur.fetchall()
                if len(ids) != 1:
                    raise ValueError(f"Expected one NSE Nifty 50 spot instrument, found {len(ids)}.")
                cur.execute("SELECT count(*), min(timestamp), max(timestamp) "
                            "FROM ohlcv_1min WHERE instrument_id = %s", ids[0])
                rows, first, last = cur.fetchone()
                if rows == 0:
                    raise ValueError("The Nifty 50 one-minute table has no rows for this instrument.")
                destination.parent.mkdir(exist_ok=True)
                with NamedTemporaryFile(dir=destination.parent, delete=False) as raw:
                    temporary = Path(raw.name)
                    with gzip.GzipFile(fileobj=raw, mode="wb") as output:
                        query = cur.mogrify(
                            "COPY (SELECT timestamp, open, high, low, close, volume "
                            "FROM ohlcv_1min WHERE instrument_id = %s ORDER BY timestamp) "
                            "TO STDOUT WITH CSV HEADER", ids[0]
                        )
                        cur.copy_expert(query, output)
        os.replace(temporary, destination)
        print(f"{rows:,} candles from {first} to {last} IST saved to {destination}")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
