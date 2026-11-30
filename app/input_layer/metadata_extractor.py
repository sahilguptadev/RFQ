import hashlib
import mimetypes
from pathlib import Path
from uuid import uuid4

from app.input_layer.schemas import FileMetadata


def calculate_sha256(file_path: Path) -> str:
    """Calculate SHA-256 checksum using chunk-based reading."""

    sha256_hash = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()


def extract_file_metadata(
    file_path: str | Path,
    original_filename: str | None = None,
) -> FileMetadata:
    """Extract technical metadata from a file."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {path}")

    if not path.is_file():
        raise ValueError(f"Path is not a regular file: {path}")

    file_stat = path.stat()

    if file_stat.st_size == 0:
        raise ValueError("Cannot extract metadata from an empty file.")

    filename = original_filename or path.name
    extension = Path(filename).suffix.lower()

    mime_type, _ = mimetypes.guess_type(filename)

    sha256_checksum = calculate_sha256(path)

    return FileMetadata(
        file_id=uuid4(),
        original_filename=filename,
        extension=extension,
        size_bytes=file_stat.st_size,
        mime_type=mime_type,
        sha256=sha256_checksum,
        relative_path=str(path.resolve()),
    )
