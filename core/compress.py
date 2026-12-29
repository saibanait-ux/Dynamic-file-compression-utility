import bz2
import gzip
import hashlib
import json
import lzma
import os
import shutil
import tempfile
import time

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .detector import detect_file
from .strategy import choose_strategy, Plan


try:
    import zstandard as zstd
except ImportError:
    zstd = None


try:
    import brotli
except ImportError:
    brotli = None


SUFFIX = {
    "zstd": ".zst",
    "gzip": ".gz",
    "bz2": ".bz2",
    "lzma": ".xz",
    "brotli": ".br",
    "store": ".store"
}


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            digest.update(block)

    return digest.hexdigest()


def compress_stream(
    source,
    destination,
    codec,
    level,
    chunk_size
):
    if codec == "zstd":
        if zstd is None:
            raise RuntimeError(
                "Install zstandard to use Zstandard"
            )

        compressor = zstd.ZstdCompressor(
            level=level
        )

        with open(source, "rb") as input_file:
            with open(destination, "wb") as output_file:
                with compressor.stream_writer(
                    output_file,
                    closefd=False
                ) as writer:
                    shutil.copyfileobj(
                        input_file,
                        writer,
                        length=chunk_size
                    )

    elif codec == "gzip":
        with open(source, "rb") as input_file:
            with gzip.open(
                destination,
                "wb",
                compresslevel=max(1, min(9, level))
            ) as output_file:
                shutil.copyfileobj(
                    input_file,
                    output_file,
                    chunk_size
                )

    elif codec == "bz2":
        with open(source, "rb") as input_file:
            with bz2.open(
                destination,
                "wb",
                compresslevel=max(1, min(9, level))
            ) as output_file:
                shutil.copyfileobj(
                    input_file,
                    output_file,
                    chunk_size
                )

    elif codec == "lzma":
        with open(source, "rb") as input_file:
            with lzma.open(
                destination,
                "wb",
                preset=max(0, min(9, level))
            ) as output_file:
                shutil.copyfileobj(
                    input_file,
                    output_file,
                    chunk_size
                )

    elif codec == "brotli":
        if brotli is None:
            raise RuntimeError(
                "Install brotli to use Brotli"
            )

        compressor = brotli.Compressor(
            quality=max(0, min(11, level))
        )

        with open(source, "rb") as input_file:
            with open(destination, "wb") as output_file:
                for block in iter(
                    lambda: input_file.read(chunk_size),
                    b""
                ):
                    output_file.write(
                        compressor.process(block)
                    )

                output_file.write(
                    compressor.finish()
                )

    elif codec == "store":
        shutil.copyfile(source, destination)

    else:
        raise ValueError(
            f"Unsupported codec: {codec}"
        )


def parallel_zstd_compress(
    source,
    destination,
    level,
    chunk_size,
    workers
):
    if zstd is None:
        raise RuntimeError(
            "Install zstandard for parallel compression"
        )

    compressor = zstd.ZstdCompressor(
        level=level
    )

    def encode(chunk):
        return compressor.compress(chunk)

    with open(source, "rb") as input_file:
        with open(destination, "wb") as output_file:
            with ThreadPoolExecutor(
                max_workers=workers
            ) as pool:

                while True:
                    batch = []

                    for _ in range(workers * 2):
                        chunk = input_file.read(chunk_size)

                        if not chunk:
                            break

                        batch.append(chunk)

                    if not batch:
                        break

                    for frame in pool.map(encode, batch):
                        output_file.write(frame)


def compress_file(
    source,
    destination=None,
    mode="auto",
    workers=0,
    codec=None
):
    source = Path(source).resolve()

    if not source.is_file():
        raise FileNotFoundError(source)

    if workers < 0 or workers > 32:
        raise ValueError(
            "workers must be between 0 and 32"
        )

    detection = detect_file(source)

    plan = choose_strategy(
        source,
        mode,
        detection
    )

    if codec is not None:
        if codec not in {
            "zstd", "gzip", "bz2",
            "lzma", "brotli", "store"
        }:
            raise ValueError("Unsupported codec")

        levels = {
            "zstd": 6,
            "gzip": 6,
            "bz2": 6,
            "lzma": 6,
            "brotli": 6,
            "store": 0
        }

        plan = Plan(
            codec,
            levels[codec],
            plan.chunk_size,
            codec == "store"
        )

    suffix = SUFFIX[plan.codec]

    destination = (
        Path(destination).resolve()
        if destination
        else source.with_name(source.name + suffix)
    )

    if source == destination:
        raise ValueError(
            "Source and destination must differ"
        )

    if destination.exists():
        raise FileExistsError(destination)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.",
        dir=destination.parent
    )

    os.close(fd)

    started = time.perf_counter()

    try:
        if plan.codec == "zstd" and workers > 1:
            parallel_zstd_compress(
                source,
                temporary_name,
                plan.level,
                plan.chunk_size,
                workers
            )
        else:
            compress_stream(
                source,
                temporary_name,
                plan.codec,
                plan.level,
                plan.chunk_size
            )

        compressed_size = Path(
            temporary_name
        ).stat().st_size

        original_size = source.stat().st_size

        elapsed = time.perf_counter() - started

        manifest = {
            "format": "DFC-SIDECAR",
            "version": 1,
            "source": source.name,
            "output": destination.name,
            "codec": plan.codec,
            "level": plan.level,
            "original_size": original_size,
            "compressed_size": compressed_size,
            "compression_ratio": (
                compressed_size / original_size
                if original_size else 1.0
            ),
            "space_saved_percent": (
                (1 - compressed_size / original_size) * 100
                if original_size else 0.0
            ),
            "sha256": sha256_file(source),
            "compression_time_seconds": round(
                elapsed, 6
            ),
            "parallel": (
                plan.codec == "zstd" and workers > 1
            ),
            "workers": (
                workers
                if plan.codec == "zstd" and workers > 1
                else 0
            )
        }

        manifest_path = Path(
            str(destination) + ".dfc.json"
        )

        if manifest_path.exists():
            raise FileExistsError(manifest_path)

        os.replace(
            temporary_name,
            destination
        )

        temporary_manifest = Path(
            str(manifest_path) + ".tmp"
        )

        temporary_manifest.write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8"
        )

        os.replace(
            temporary_manifest,
            manifest_path
        )

        from processing.telemetry import record_telemetry

        record_telemetry({
            "filename": source.name,
            "codec": plan.codec,
            "level": plan.level,
            "original_bytes": original_size,
            "compressed_bytes": compressed_size,
            "compression_time_seconds": round(
                elapsed, 6
            ),
            "space_saved_percent": manifest[
                "space_saved_percent"
            ],
            "status": "success"
        })

        return {
            **manifest,
            "output_path": str(destination),
            "manifest_path": str(manifest_path)
        }

    except Exception:
        Path(temporary_name).unlink(
            missing_ok=True
        )

        raise
        
