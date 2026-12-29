from pathlib import Path

import hashlib
import json

try:
    import zstandard as zstd
except ImportError:
    zstd = None


def train_dictionary(
    paths,
    output_dir="dictionaries",
    dict_size=112 * 1024
):
    if zstd is None:
        raise RuntimeError(
            "Install zstandard to train dictionaries"
        )

    files = [
        Path(path)
        for path in paths
        if Path(path).is_file()
    ]

    samples = []

    for path in files:
        with path.open("rb") as file:
            data = file.read(256 * 1024)

            if data:
                samples.append(data)

    if len(samples) < 2:
        raise ValueError(
            "Provide at least two non-empty training files"
        )

    if sum(map(len, samples)) < dict_size * 2:
        raise ValueError(
            "Training data is too small for the requested dictionary size"
        )

    trained = zstd.train_dictionary(
        dict_size,
        samples
    )

    raw = trained.as_bytes()

    digest = hashlib.sha256(
        raw
    ).hexdigest()

    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    dictionary_path = (
        output_dir
        / f"zstd_{digest[:12]}.dict"
    )

    dictionary_path.write_bytes(raw)

    metadata = {
        "dictionary_path": str(dictionary_path),
        "sha256": digest,
        "dict_id": trained.dict_id(),
        "size": len(raw),
        "training_files": len(files)
    }

    metadata_path = dictionary_path.with_suffix(
        ".json"
    )

    metadata_path.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8"
    )

    return {
        **metadata,
        "metadata_path": str(metadata_path)
    }
  
