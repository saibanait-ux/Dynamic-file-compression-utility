import os
import tempfile
import time
import csv

from pathlib import Path

from core.compress import compress_file
from core.verify import decompress_file


def run_benchmarks():
    results = []

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)

        samples = {
            "text": (
                "DFC benchmark log record: "
                "pipeline completed successfully.\n"
                * 200000
            ).encode(),

            "binary": os.urandom(
                5 * 1024 * 1024
            )
        }

        for label, data in samples.items():
            source = root / f"{label}.dat"
            source.write_bytes(data)

            for mode in [
                "auto",
                "fast",
                "balanced",
                "max"
            ]:
                output = root / (
                    f"{label}_{mode}.compressed"
                )

                start = time.perf_counter()

                result = compress_file(
                    source,
                    output,
                    mode
                )

                compression_time = (
                    time.perf_counter() - start
                )

                restored = root / (
                    f"{label}_{mode}.restored"
                )

                start = time.perf_counter()

                decompress_file(
                    result["output_path"],
                    restored
                )

                decompression_time = (
                    time.perf_counter() - start
                )

                original_size = len(data)
                compressed_size = restored.stat().st_size

                results.append({
                    "sample": label,
                    "mode": mode,
                    "codec": result["codec"],
                    "original_bytes": original_size,
                    "compressed_bytes": result[
                        "compressed_size"
                    ],
                    "space_saved_percent": result[
                        "space_saved_percent"
                    ],
                    "compression_seconds": compression_time,
                    "decompression_seconds": decompression_time,
                    "compression_MB_s": (
                        original_size / 1024 ** 2
                    ) / compression_time
                    if compression_time else 0,
                    "integrity": (
                        restored.read_bytes() == data
                    )
                })

    output = Path(
        "benchmark_results.csv"
    )

    with output.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print(
        f"Saved {len(results)} benchmark rows "
        f"to {output.resolve()}"
    )

    for row in results:
        print(row)


if __name__ == "__main__":
    run_benchmarks()
    
