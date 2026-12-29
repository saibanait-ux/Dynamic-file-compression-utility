from dataclasses import dataclass


VALID_MODES = {
    "auto",
    "fast",
    "balanced",
    "max",
    "archive",
    "ndjson"
}


@dataclass
class Plan:
    codec: str
    level: int
    chunk_size: int = 1024 * 1024
    store: bool = False


def choose_strategy(
    path,
    mode="auto",
    detection=None,
    threads=None
):
    if mode not in VALID_MODES:
        raise ValueError(
            f"Unsupported mode: {mode}"
        )

    if detection is None:
        from .detector import detect_file
        detection = detect_file(path)

    if detection["is_precompressed"]:
        return Plan(
            codec="store",
            level=0,
            store=True
        )

    size = detection["file_size"]
    file_type = detection["file_type"]
    stats = detection["stats"]

    chunk_size = (
        1024 * 1024
        if size < 10 * 1024 * 1024
        else 4 * 1024 * 1024
    )

    if mode == "fast":
        return Plan("zstd", 3, chunk_size)

    if mode == "balanced":
        return Plan("zstd", 6, chunk_size)

    if mode == "max":
        return Plan("lzma", 7, chunk_size)

    if mode == "archive":
        return Plan("zstd", 8, chunk_size)

    if mode == "ndjson":
        return Plan("zstd", 10, chunk_size)

    if file_type in {"csv", "json", "ndjson"}:
        return Plan("zstd", 10, chunk_size)

    if file_type in {
        "text", "log", "xml", "html", "python"
    }:
        return Plan("zstd", 8, chunk_size)

    if stats["text_ratio"] > 0.70 and stats["entropy"] < 7.7:
        return Plan("zstd", 8, chunk_size)

    if stats["entropy"] >= 7.7:
        return Plan("zstd", 3, chunk_size)

    return Plan("zstd", 6, chunk_size)
  
