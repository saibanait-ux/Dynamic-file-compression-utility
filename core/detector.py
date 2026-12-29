from pathlib import Path
import math
import mimetypes


PRECOMPRESSED = {
    ".gz", ".bz2", ".xz", ".zip", ".7z",
    ".rar", ".zst", ".br", ".jpg", ".jpeg",
    ".png", ".webp", ".mp4", ".mp3", ".pdf"
}


MAGIC = {
    b"\x1f\x8b": "gzip",
    b"BZh": "bz2",
    b"\xfd7zXZ\x00": "xz",
    b"\x28\xb5\x2f\xfd": "zstd",
    b"\x89PNG\r\n\x1a\n": "png",
    b"\xff\xd8\xff": "jpeg",
    b"GIF87a": "gif",
    b"GIF89a": "gif",
    b"%PDF": "pdf",
    b"PK\x03\x04": "zip"
}


def detect_magic(path):
    with open(path, "rb") as file:
        header = file.read(32)

    for signature, file_type in MAGIC.items():
        if header.startswith(signature):
            return file_type

    if len(header) >= 12 and header[:4] == b"RIFF":
        if header[8:12] == b"WEBP":
            return "webp"
        return "riff"

    if len(header) >= 8 and header[4:8] == b"ftyp":
        return "mp4"

    if header.startswith(b"PAR1"):
        return "parquet"

    return None


def sample_statistics(path, sample_size=256 * 1024):
    with open(path, "rb") as file:
        data = file.read(sample_size)

    if not data:
        return {
            "sample_size": 0,
            "entropy": 0.0,
            "text_ratio": 1.0,
            "newline_count": 0
        }

    frequencies = {}
    for byte in data:
        frequencies[byte] = frequencies.get(byte, 0) + 1

    entropy = 0.0
    total = len(data)

    for count in frequencies.values():
        probability = count / total
        entropy -= probability * math.log2(probability)

    printable = sum(
        1 for byte in data
        if byte in (9, 10, 13) or 32 <= byte <= 126
    )

    return {
        "sample_size": total,
        "entropy": round(entropy, 4),
        "text_ratio": round(printable / total, 4),
        "newline_count": data.count(b"\n"),
        "comma_count": data.count(b","),
        "tab_count": data.count(b"\t")
    }


def detect_file_type(path):
    path = Path(path)
    magic_type = detect_magic(path)

    if magic_type:
        return magic_type

    extension = path.suffix.lower()

    extension_types = {
        ".txt": "text",
        ".csv": "csv",
        ".json": "json",
        ".ndjson": "ndjson",
        ".log": "log",
        ".xml": "xml",
        ".html": "html",
        ".py": "python",
        ".parquet": "parquet",
        ".xlsx": "xlsx"
    }

    return extension_types.get(extension, "unknown")


def detect_file(path, sample_size=256 * 1024):
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    file_type = detect_file_type(path)
    mime_type, _ = mimetypes.guess_type(str(path))

    return {
        "filename": path.name,
        "extension": path.suffix.lower(),
        "file_size": path.stat().st_size,
        "file_type": file_type,
        "mime_type": mime_type or "application/octet-stream",
        "is_precompressed": path.suffix.lower() in PRECOMPRESSED,
        "stats": sample_statistics(path, sample_size)
    }
  
