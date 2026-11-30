import shutil
import zipfile
from pathlib import Path, PurePosixPath

DEFAULT_MAX_FILES = 500
DEFAULT_MAX_EXTRACTED_SIZE_BYTES = 500 * 1024 * 1024  # 500 MB


class ArchiveExtractionError(Exception):
    """Raised when archive extraction fails."""


def _is_safe_archive_path(
    member_name: str,
    destination: Path,
) -> bool:
    """Prevent path traversal outside the extraction directory."""

    member_path = PurePosixPath(member_name)

    if member_path.is_absolute() or ".." in member_path.parts:
        return False

    target_path = (destination / Path(*member_path.parts)).resolve()

    try:
        target_path.relative_to(destination.resolve())
        return True
    except ValueError:
        return False


def extract_zip_archive(
    archive_path: str | Path,
    destination: str | Path,
    max_files: int = DEFAULT_MAX_FILES,
    max_extracted_size_bytes: int = DEFAULT_MAX_EXTRACTED_SIZE_BYTES,
) -> list[Path]:
    """Safely extract a ZIP archive without recursively extracting nested ZIPs."""

    archive = Path(archive_path)
    output_dir = Path(destination).resolve()

    if not archive.exists():
        raise FileNotFoundError(f"Archive does not exist: {archive}")

    if not archive.is_file():
        raise ValueError("Archive path must point to a file.")

    if not zipfile.is_zipfile(archive):
        raise ArchiveExtractionError("Invalid or corrupted ZIP archive.")

    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(archive, "r") as zip_file:
            members = zip_file.infolist()

            if len(members) > max_files:
                raise ArchiveExtractionError(
                    f"Archive exceeds maximum file count of {max_files}."
                )

            total_size = sum(member.file_size for member in members)

            if total_size > max_extracted_size_bytes:
                raise ArchiveExtractionError(
                    "Archive exceeds maximum extracted size limit."
                )

            extracted_files: list[Path] = []

            for member in members:
                if not _is_safe_archive_path(member.filename, output_dir):
                    raise ArchiveExtractionError(
                        f"Unsafe archive path detected: {member.filename}"
                    )

                if member.is_dir():
                    continue

                target_path = (
                    output_dir / Path(*PurePosixPath(member.filename).parts)
                ).resolve()

                target_path.parent.mkdir(parents=True, exist_ok=True)

                with zip_file.open(member) as source:
                    with target_path.open("xb") as target:
                        shutil.copyfileobj(source, target)

                extracted_files.append(target_path)

            return extracted_files

    except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
        raise ArchiveExtractionError(f"Archive extraction failed: {exc}") from exc
