from core.compress import compress_file
from core.verify import (
    decompress_file,
    verify_manifest
)

from processing.archive import (
    compress_folder,
    decompress_folder_archive
)


class DFC:
    """Python API for Dynamic File Compression Utility."""

    def compress(
        self,
        source,
        destination=None,
        mode="auto",
        codec=None,
        workers=0
    ):
        return compress_file(
            source=source,
            destination=destination,
            mode=mode,
            workers=workers,
            codec=codec
        )

    def decompress(
        self,
        source,
        destination=None,
        overwrite=False
    ):
        if str(source).endswith(".tar.zst"):
            return decompress_folder_archive(
                source,
                destination,
                overwrite
            )

        return decompress_file(
            source,
            destination,
            overwrite=overwrite
        )

    def compress_folder(
        self,
        folder,
        destination=None,
        level=8
    ):
        return compress_folder(
            folder,
            destination,
            level
        )

    def verify(self, manifest_path):
        return verify_manifest(
            manifest_path
        )
      
