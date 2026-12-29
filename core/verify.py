import bz2
import gzip
import hashlib
import json
import lzma
import os
import shutil
import tempfile

from pathlib import Path


try:
    import zstandard as zstd
except ImportError:
    zstd = None


try:
    import brotli
except ImportError:
    brotli = None


EXTENSIONS = {
    ".zst": "zstd",
    ".gz": "gzip",
    ".bz2": "bz2",
    ".xz": "lzma",
    ".br": "brotli",
    ".store": "store"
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


def get_codec(source, manifest=None):
    if manifest and manifest.get("codec"):
        return manifest["codec"]

    suffix = Path(source).suffix.lower()

    if suffix not in EXTENSIONS:
        raise ValueError(
            "Cannot detect codec. Supply a valid manifest "
            "or a supported compressed-file extension."
        )

    return EXTENSIONS[suffix]


def decompress_stream(source, destination, codec):
    if codec == "store":
        shutil.copyfile(source, destination)

    elif codec == "zstd":
        if zstd is None:
            raise RuntimeError("Install zstandard")

        with open(source, "rb") as input_file:
            with open(destination, "wb") as output_file:
                with zstd.ZstdDecompressor().stream_reader(
                    input_file
                ) as reader:
                    shutil.copyfileobj(
                        reader,
                        output_file,
                        1024 * 1024
                    )

    elif codec == "gzip":
        with gzip.open(source, "rb") as input_file:
            with open(destination, "wb") as output_file:
                shutil.copyfileobj(
                    input_file,
                    output_file,
                    1024 * 1024
                )

    elif codec == "bz2":
        with bz2.open(source, "rb") as input_file:
            with open(destination, "wb") as output_file:
                shutil.copyfileobj(
                    input_file,
                    output_file,
                    1024 * 1024
                )

    elif codec == "lzma":
        with lzma.open(source, "rb") as input_file:
            with open(destination, "wb") as output_file:
                shutil.copyfileobj(
                    input_file,
                    output_file,
                    1024 * 1024
                )

    elif codec == "brotli":
        if brotli is None:
            raise RuntimeError("Install brotli")

        decompressor = brotli.Decompressor()

        with open(source, "rb") as input_file:
            with open(destination, "wb") as output_file:
                for block in iter(
                    lambda: input_file.read(1024 * 1024),
                    b""
                ):
                    output_file.write(
                        decompressor.process(block)
                    )

        if not decompressor.is_finished():
            raise ValueError(
                "Incomplete Brotli compressed stream"
            )

    else:
        raise ValueError(
            f"Unsupported codec: {codec}"
        )


def decompress_file(
    source,
    destination=None,
    codec=None,
    overwrite=False
):
    source = Path(source).resolve()

    if not source.is_file():
        raise FileNotFoundError(source)

    manifest_path = Path(
        str(source) + ".dfc.json"
    )

    manifest = None

    if manifest_path.exists():
        manifest = json.loads(
            manifest_path.read_text(
                encoding="utf-8"
            )
        )

    codec = codec or get_codec(
        source,
        manifest
    )

    if destination:
        destination = Path(destination).resolve()
    elif manifest:
        destination = source.parent / manifest["source"]
    else:
        destination = source.with_suffix("")

    if source == destination:
        raise ValueError(
            "Source and destination must differ"
        )

    if destination.exists() and not overwrite:
        raise FileExistsError(destination)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fd, temporary_name = tempfile.mkstemp(
        prefix=".dfc_restore_",
        dir=destination.parent
    )

    os.close(fd)

    try:
        decompress_stream(
            source,
            temporary_name,
            codec
        )

        if manifest:
            expected_hash = manifest.get("sha256")

            if expected_hash:
                actual_hash = sha256_file(
                    temporary_name
                )

                if actual_hash != expected_hash:
                    raise ValueError(
                        "SHA-256 integrity verification failed"
                    )

            expected_size = manifest.get(
                "original_size"
            )

            if (
                expected_size is not None
                and Path(temporary_name).stat().st_size
                != expected_size
            ):
                raise ValueError(
                    "Restored file size does not match manifest"
                )

        os.replace(
            temporary_name,
            destination
        )

        return {
            "output_path": str(destination),
            "codec": codec,
            "verified": bool(manifest)
        }

    except Exception:
        Path(temporary_name).unlink(
            missing_ok=True
        )

        raise


def verify_manifest(manifest_path):
    manifest_path = Path(
        manifest_path
    ).resolve()

    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)

    manifest = json.loads(
        manifest_path.read_text(
            encoding="utf-8"
        )
    )

    output_name = manifest.get("output")

    if not output_name:
        raise ValueError(
            "Manifest does not contain output filename"
        )

    compressed_file = (
        manifest_path.parent / output_name
    )

    if not compressed_file.is_file():
        raise FileNotFoundError(compressed_file)

    with tempfile.TemporaryDirectory() as td:
        restored = Path(td) / "restored"

        decompress_stream(
            compressed_file,
            restored,
            manifest["codec"]
        )

        actual_hash = sha256_file(restored)
        expected_hash = manifest["sha256"]

        actual_size = restored.stat().st_size
        expected_size = manifest["original_size"]

        checksum_match = (
            actual_hash == expected_hash
        )

        size_match = (
            actual_size == expected_size
        )

        return {
            "verified": (
                checksum_match and size_match
            ),
            "checksum_match": checksum_match,
            "size_match": size_match,
            "actual_sha256": actual_hash,
            "expected_sha256": expected_hash,
            "actual_size": actual_size,
            "expected_size": expected_size,
            "codec": manifest["codec"]
        }
        
