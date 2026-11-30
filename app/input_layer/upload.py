import hashlib
import logging
import mimetypes
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import UploadFile

from app.input_layer.archive_handler import (
    ArchiveExtractionError,
    extract_zip_archive,
)
from app.input_layer.file_detector import detect_file_format
from app.input_layer.file_validator import validate_file
from app.input_layer.manifest_generator import (
    build_package_manifest,
    save_package_manifest,
)
from app.input_layer.metadata_extractor import extract_file_metadata
from app.input_layer.schemas import (
    FileMetadata,
    FileStatus,
    IngestionStatus,
    RFQPackage,
)
from app.input_layer.storage import (
    DEFAULT_RAW_STORAGE_DIR,
    create_package_directory,
    store_uploaded_file,
)

logger = logging.getLogger(__name__)


def _create_file_metadata(
    file_path: Path,
    package_dir: Path,
    original_filename: str,
    file_id: UUID | None = None,
) -> FileMetadata:
    """Create metadata even when normal metadata extraction is not possible."""

    file_stat = file_path.stat()
    extension = Path(original_filename).suffix.lower()
    mime_type, _ = mimetypes.guess_type(original_filename)

    sha256_hash = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256_hash.update(chunk)

    return FileMetadata(
        file_id=file_id or uuid4(),
        original_filename=original_filename,
        relative_path=file_path.relative_to(package_dir).as_posix(),
        extension=extension,
        mime_type=mime_type,
        size_bytes=file_stat.st_size,
        sha256=sha256_hash.hexdigest(),
        status=FileStatus.INVALID,
    )


def _process_file(
    file_path: Path,
    package_dir: Path,
    original_filename: str,
) -> FileMetadata:
    """Detect, validate and extract metadata for one document."""

    detection = detect_file_format(file_path)

    # Create metadata first so even invalid files can be represented.
    if file_path.stat().st_size == 0:
        return _create_file_metadata(
            file_path=file_path,
            package_dir=package_dir,
            original_filename=original_filename,
        )

    metadata = extract_file_metadata(
        file_path=file_path,
        original_filename=original_filename,
    )

    validation = validate_file(
        file_path=file_path,
        file_id=metadata.file_id,
        detection_result=detection,
    )

    if not detection.is_supported:
        status = FileStatus.UNSUPPORTED
    else:
        status = validation.status

    return metadata.model_copy(
        update={
            "relative_path": file_path.relative_to(package_dir).as_posix(),
            "detected_format": detection.detected_format,
            "mime_type": detection.mime_type,
            "status": status,
        }
    )


async def ingest_package(
    files: list[UploadFile],
    package_name: str,
    storage_root: str | Path = DEFAULT_RAW_STORAGE_DIR,
) -> RFQPackage:
    """Ingest uploaded files and generate an RFQ package manifest."""

    if not files:
        raise ValueError("At least one file must be uploaded.")

    valid_uploads = [uploaded_file for uploaded_file in files if uploaded_file.filename]

    if not valid_uploads:
        raise ValueError("No valid filenames were provided.")

    package_id = uuid4()

    package_dir = create_package_directory(
        package_id=package_id,
        storage_root=storage_root,
    )

    package = RFQPackage(
        package_id=package_id,
        package_name=package_name,
        status=IngestionStatus.RECEIVED,
    )

    has_failures = False

    try:
        package.status = IngestionStatus.EXTRACTING

        for uploaded_file in valid_uploads:
            try:
                original_path = store_uploaded_file(
                    source=uploaded_file.file,
                    original_filename=uploaded_file.filename,
                    destination_dir=package_dir / "original",
                )

                detection = detect_file_format(original_path)

                if detection.detected_format.value == "ZIP":
                    if package.original_archive_name is None:
                        package.original_archive_name = uploaded_file.filename

                    validation = validate_file(
                        file_path=original_path,
                        file_id=uuid4(),
                        detection_result=detection,
                    )

                    if not validation.is_valid:
                        has_failures = True
                        logger.warning(
                            "Invalid ZIP archive: %s. Errors: %s",
                            uploaded_file.filename,
                            validation.errors,
                        )
                        continue

                    package.status = IngestionStatus.EXTRACTING

                    extracted_paths = extract_zip_archive(
                        archive_path=original_path,
                        destination=package_dir / "extracted",
                    )

                    for extracted_path in extracted_paths:
                        try:
                            original_name = extracted_path.relative_to(
                                package_dir / "extracted"
                            ).as_posix()

                            package.status = IngestionStatus.VALIDATING

                            metadata = _process_file(
                                file_path=extracted_path,
                                package_dir=package_dir,
                                original_filename=original_name,
                            )

                            package.files.append(metadata)

                            if metadata.status != FileStatus.VALID:
                                has_failures = True

                        except (OSError, ValueError) as exc:
                            has_failures = True
                            logger.exception(
                                "Unable to process extracted file %s: %s",
                                extracted_path,
                                exc,
                            )

                else:
                    package.status = IngestionStatus.VALIDATING

                    metadata = _process_file(
                        file_path=original_path,
                        package_dir=package_dir,
                        original_filename=uploaded_file.filename,
                    )

                    package.files.append(metadata)

                    if metadata.status != FileStatus.VALID:
                        has_failures = True

            except ArchiveExtractionError:
                has_failures = True
                logger.exception(
                    "Archive extraction failed for %s",
                    uploaded_file.filename,
                )

            except (OSError, ValueError) as exc:
                has_failures = True
                logger.exception(
                    "Unable to process uploaded file %s: %s",
                    uploaded_file.filename,
                    exc,
                )

        valid_file_count = sum(
            1 for file in package.files if file.status == FileStatus.VALID
        )

        if valid_file_count == 0:
            package.status = IngestionStatus.FAILED
        elif has_failures:
            package.status = IngestionStatus.PARTIAL
        else:
            package.status = IngestionStatus.INGESTED


    except Exception:
        package.status = IngestionStatus.FAILED
        raise

    finally:
        package.updated_at = datetime.now(UTC)

        manifest = build_package_manifest(package)

        save_package_manifest(
            manifest=manifest,
            package_dir=package_dir,
        )

    return package
