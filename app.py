from dotenv import load_dotenv
load_dotenv()

import csv
import io
import logging
import os

from psycopg import sql

from db import get_connection
from mailer import send_email


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)

TABLES = [
    table.strip()
    for table in os.environ["TABLES"].split(",")
    if table.strip()
]


def get_table_count(cursor, table: str) -> int:
    cursor.execute(
        sql.SQL("SELECT COUNT(*) FROM {}").format(
            sql.Identifier(table)
        )
    )
    return cursor.fetchone()[0]


def main():
    conn = get_connection()

    try:
        rows = []

        with conn.cursor() as cursor:
            for table in TABLES:
                logger.info("Counting rows in %s", table)

                count = get_table_count(cursor, table)

                rows.append(
                    {
                        "Table": table,
                        "Data Count": count,
                    }
                )

        output = io.StringIO()

        writer = csv.DictWriter(
            output,
            fieldnames=["Table", "Data Count"],
        )

        writer.writeheader()
        writer.writerows(rows)

        csv_content = output.getvalue()

        logger.info("CSV generated successfully.")

        send_email(csv_content)

        logger.info("Job completed successfully.")

    finally:
        conn.close()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception("Job failed.")
        raise