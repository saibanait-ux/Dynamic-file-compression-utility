import argparse
import json

from core.compress import compress_file
from core.verify import (
    decompress_file,
    verify_manifest
)

from processing.archive import (
    compress_folder,
    decompress_folder_archive
)

from processing.dict_train import train_dictionary


def main():
    parser = argparse.ArgumentParser(
        prog="dfc",
        description="Dynamic File Compression Utility"
    )

    subcommands = parser.add_subparsers(
        dest="command",
        required=True
    )

    compress_parser = subcommands.add_parser(
        "compress",
        help="Compress a file"
    )

    compress_parser.add_argument(
        "source"
    )

    compress_parser.add_argument(
        "-o",
        "--output"
    )

    compress_parser.add_argument(
        "--mode",
        choices=[
            "auto",
            "fast",
            "balanced",
            "max",
            "ndjson"
        ],
        default="auto"
    )

    compress_parser.add_argument(
        "--codec",
        choices=[
            "zstd",
            "gzip",
            "bz2",
            "lzma",
            "brotli",
            "store"
        ]
    )

    compress_parser.add_argument(
        "--workers",
        type=int,
        default=0
    )

    archive_parser = subcommands.add_parser(
        "archive",
        help="Compress a folder as TAR + Zstandard"
    )

    archive_parser.add_argument(
        "folder"
    )

    archive_parser.add_argument(
        "-o",
        "--output"
    )

    archive_parser.add_argument(
        "--level",
        type=int,
        default=8
    )

    decompress_parser = subcommands.add_parser(
        "decompress",
        help="Decompress a file or archive"
    )

    decompress_parser.add_argument(
        "source"
    )

    decompress_parser.add_argument(
        "-o",
        "--output"
    )

    decompress_parser.add_argument(
        "--overwrite",
        action="store_true"
    )

    verify_parser = subcommands.add_parser(
        "verify",
        help="Verify a DFC sidecar manifest"
    )

    verify_parser.add_argument(
        "manifest"
    )

    dictionary_parser = subcommands.add_parser(
        "train-dict",
        help="Train a Zstandard dictionary"
    )

    dictionary_parser.add_argument(
        "files",
        nargs="+"
    )

    dictionary_parser.add_argument(
        "--output-dir",
        default="dictionaries"
    )

    dictionary_parser.add_argument(
        "--size",
        type=int,
        default=112 * 1024
    )

    args = parser.parse_args()

    if args.command == "compress":
        result = compress_file(
            args.source,
            args.output,
            args.mode,
            workers=args.workers,
            codec=args.codec
        )

    elif args.command == "archive":
        result = compress_folder(
            args.folder,
            args.output,
            args.level
        )

    elif args.command == "decompress":
        if args.source.endswith(".tar.zst"):
            result = decompress_folder_archive(
                args.source,
                args.output,
                args.overwrite
            )
        else:
            result = decompress_file(
                args.source,
                args.output,
                overwrite=args.overwrite
            )

    elif args.command == "verify":
        result = verify_manifest(
            args.manifest
        )

    elif args.command == "train-dict":
        result = train_dictionary(
            args.files,
            args.output_dir,
            args.size
        )

    else:
        parser.error("Unknown command")
        return

    print(
        json.dumps(
            result,
            indent=2,
            default=str
        )
    )


if __name__ == "__main__":
    main()
    
