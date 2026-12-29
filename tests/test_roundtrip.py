import pytest

from core.compress import compress_file
from core.verify import (
    decompress_file,
    verify_manifest
)


def test_text_roundtrip(tmp_path):
    original = (
        b"DFC lossless compression test\n" * 1000
    )

    source = tmp_path / "input.txt"
    source.write_bytes(original)

    result = compress_file(
        source,
        mode="max"
    )

    restored = tmp_path / "restored.txt"

    decompress_file(
        result["output_path"],
        restored
    )

    assert restored.read_bytes() == original

    verification = verify_manifest(
        result["manifest_path"]
    )

    assert verification["verified"]


def test_empty_file(tmp_path):
    source = tmp_path / "empty.txt"
    source.write_bytes(b"")

    result = compress_file(
        source,
        mode="max"
    )

    restored = tmp_path / "empty_restored.txt"

    decompress_file(
        result["output_path"],
        restored
    )

    assert restored.read_bytes() == b""


@pytest.mark.parametrize(
    "codec",
    ["gzip", "bz2", "lzma", "brotli"]
)
def test_explicit_codec_roundtrip(
    tmp_path,
    codec
):
    original = (
        b"codec compatibility check\n" * 300
    )

    source = tmp_path / "codec_input.txt"
    source.write_bytes(original)

    result = compress_file(
        source,
        mode="balanced",
        codec=codec
    )

    restored = (
        tmp_path / f"restored_{codec}.bin"
    )

    decompress_file(
        result["output_path"],
        restored
    )

    assert restored.read_bytes() == original
  
