import csv

from pathlib import Path
from datetime import datetime, timezone


FIELDS = [
    "timestamp",
    "filename",
    "codec",
    "level",
    "original_bytes",
    "compressed_bytes",
    "compression_time_seconds",
    "space_saved_percent",
    "status",
    "error"
]


def record_telemetry(
    record,
    output_path="telemetry/operations.csv"
):
    path = Path(output_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    row = {
        field: record.get(field, "")
        for field in FIELDS
    }

    row["timestamp"] = (
        row["timestamp"]
        or datetime.now(timezone.utc).isoformat()
    )

    new_file = (
        not path.exists()
        or path.stat().st_size == 0
    )

    with path.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDS
        )

        if new_file:
            writer.writeheader()

        writer.writerow(row)
      
