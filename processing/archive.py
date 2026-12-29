import os
import tarfile
import tempfile
import shutil

from pathlib import Path

try:
    import zstandard as zstd
except ImportError:
    zstd = None


def compress_folder(
    folder,
    destination=None,
    level=8
):
    source = Path(folder).resolve()

    if not source.is_dir():
        raise NotADirectoryError(source)

    if not 1 <= level <= 22:
        raise ValueError(
            "Zstandard level must be between 1 and 22"
        )

    destination = (
        Path(destination).resolve()
        if destination
        else source.parent / f"{source.name}.tar.zst"
    )

    if destination.exists():
        raise FileExistsError(destination)

    if source == destination or source in destination.parents:
        raise ValueError(
            "Archive destination cannot be inside source folder"
        )

    if zstd is None:
        raise RuntimeError(
            "Install zstandard to create archives"
        )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fd, temporary_name = tempfile.mkstemp(
        dir=destination.parent
    )
    os.close(fd)

    try:
        with open(temporary_name, "wb") as raw:
            with zstd.ZstdCompressor(
                level=level
            ).stream_writer(
                raw,
                closefd=False
            ) as compressed:

                with tarfile.open(
                    fileobj=compressed,
                    mode="w|"
                ) as archive:

                    for item in sorted(
                        source.rglob("*")
                    ):
                        if item.is_symlink():
                            raise ValueError(
                                f"Symlinks are not supported: {item}"
                            )

                        if not (
                            item.is_file()
                            or item.is_dir()
                        ):
                            raise ValueError(
                                f"Unsupported filesystem entry: {item}"
                            )

                        archive.add(
                            item,
                            arcname=str(
                                Path(source.name)
                                / item.relative_to(source)
                            ),
                            recursive=False
                        )

        os.replace(
            temporary_name,
            destination
        )

    except Exception:
        Path(temporary_name).unlink(
            missing_ok=True
        )
        raise

    files = sum(
        item.is_file()
        for item in source.rglob("*")
    )

    return {
        "output_path": str(destination),
        "file_count": files,
        "compressed_size": destination.stat().st_size,
        "codec": "zstd",
        "archive_format": "tar"
    }


def decompress_folder_archive(
    source,
    destination=None,
    overwrite=False,
    max_total_bytes=5 * 1024 ** 3,
    max_members=100000
):
    source = Path(source).resolve()

    if not source.is_file():
        raise FileNotFoundError(source)

    if zstd is None:
        raise RuntimeError(
            "Install zstandard to extract archives"
        )

    if source.name.endswith(".tar.zst"):
        default_name = source.name[:-8]
    else:
        default_name = source.stem

    destination = (
        Path(destination).resolve()
        if destination
        else source.parent / default_name
    )

    if destination.exists() and not overwrite:
        raise FileExistsError(destination)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_dir = Path(
        tempfile.mkdtemp(
            prefix="dfc_extract_",
            dir=destination.parent
        )
    )

    total_bytes = 0
    member_count = 0

    try:
        with open(source, "rb") as raw:
            with zstd.ZstdDecompressor().stream_reader(
                raw
            ) as reader:

                with tarfile.open(
                    fileobj=reader,
                    mode="r|"
                ) as archive:

                    for member in archive:
                        member_count += 1

                        if member_count > max_members:
                            raise ValueError(
                                "Archive member limit exceeded"
                            )

                        relative_path = Path(
                            member.name
                        )

                        if (
                            relative_path.is_absolute()
                            or ".." in relative_path.parts
                        ):
                            raise ValueError(
                                "Unsafe archive path"
                            )

                        if not (
                            member.isdir()
                            or member.isfile()
                        ):
                            raise ValueError(
                                "Links and special archive entries are not allowed"
                            )

                        if member.size < 0:
                            raise ValueError(
                                "Invalid archive member size"
                            )

                        total_bytes += member.size

                        if total_bytes > max_total_bytes:
                            raise ValueError(
                                "Archive extraction size limit exceeded"
                            )

                        target = (
                            temporary_dir / relative_path
                        ).resolve()

                        if (
                            temporary_dir.resolve()
                            not in target.parents
                            and target != temporary_dir.resolve()
                        ):
                            raise ValueError(
                                "Unsafe archive path"
                            )

                        if member.isdir():
                            target.mkdir(
                                parents=True,
                                exist_ok=True
                            )

                        else:
                            target.parent.mkdir(
                                parents=True,
                                exist_ok=True
                            )

                            source_file = archive.extractfile(
                                member
                            )

                            if source_file is None:
                                raise ValueError(
                                    "Could not read archive member"
                                )

                            with source_file:
                                with open(target, "wb") as output:
                                    shutil.copyfileobj(
                                        source_file,
                                        output,
                                        1024 * 1024
                                    )

        if destination.exists():
            if destination.is_dir():
                shutil.rmtree(destination)
            else:
                destination.unlink()

        os.replace(
            temporary_dir,
            destination
        )

        return {
            "output_path": str(destination),
            "members": member_count,
            "extracted_bytes": total_bytes
        }

    except Exception:
        shutil.rmtree(
            temporary_dir,
            ignore_errors=True
        )
        raise
        
