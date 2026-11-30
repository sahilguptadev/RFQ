import shutil
from pathlib import Path, PurePath
from typing import BinaryIO
from uuid import UUID

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RAW_STORAGE_DIR = PROJECT_ROOT / "data" / "raw"


def create_package_directory(
    package_id: UUID,
    storage_root: str | Path = DEFAULT_RAW_STORAGE_DIR,
) -> Path:
    """Create the directory structure for an RFQ package."""

    package_dir = Path(storage_root).resolve() / str(package_id)

    original_dir = package_dir / "original"
    extracted_dir = package_dir / "extracted"

    original_dir.mkdir(parents=True, exist_ok=True)
    extracted_dir.mkdir(parents=True, exist_ok=True)

    return package_dir


def get_package_directory(
    package_id: UUID,
    storage_root: str | Path = DEFAULT_RAW_STORAGE_DIR,
) -> Path:
    """Return the storage directory of an existing RFQ package."""

    package_dir = Path(storage_root).resolve() / str(package_id)

    if not package_dir.exists() or not package_dir.is_dir():
        raise FileNotFoundError(f"Package directory not found: {package_id}")

    return package_dir


def store_uploaded_file(
    source: BinaryIO,
    original_filename: str,
    destination_dir: str | Path,
) -> Path:
    """Store an uploaded file without overwriting existing files."""

    filename = PurePath(original_filename).name

    if not filename or filename in {".", ".."}:
        raise ValueError("Invalid filename.")

    destination = Path(destination_dir).resolve()

    if not destination.exists() or not destination.is_dir():
        raise FileNotFoundError(f"Destination directory does not exist: {destination}")

    file_path = destination / filename

    # Avoid overwriting files with duplicate names.
    if file_path.exists():
        stem = file_path.stem
        suffix = file_path.suffix
        counter = 1

        while file_path.exists():
            file_path = destination / f"{stem}_{counter}{suffix}"
            counter += 1

    try:
        source.seek(0)

        with file_path.open("xb") as destination_file:
            shutil.copyfileobj(source, destination_file)

        return file_path

    except OSError:
        file_path.unlink(missing_ok=True)
        raise
