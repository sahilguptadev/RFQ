import zipfile
from pathlib import Path

from app.input_layer.schemas import (
    FileDetectionResult,
    FileStatus,
    FileValidationResult,
)

DEFAULT_MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB

ZIP_BASED_FORMATS = {
    "ZIP",
    "DOCX",
    "XLSX",
    "PPTX",
}


def validate_file(
    file_path: Path,
    file_id: str,
    detection_result: FileDetectionResult,
    max_file_size_bytes: int = DEFAULT_MAX_FILE_SIZE_BYTES,
) -> FileValidationResult:
    errors: list[str] = []
    warnings: list[str] = []

    if not file_path.exists():
        errors.append("File does not exist.")

    elif not file_path.is_file():
        errors.append("Path does not point to a regular file.")

    else:
        try:
            file_size = file_path.stat().st_size

            if file_size == 0:
                errors.append("File is empty.")

            if file_size > max_file_size_bytes:
                errors.append(
                    f"File exceeds the maximum allowed size "
                    f"of {max_file_size_bytes} bytes."
                )

            if not detection_result.is_supported:
                errors.append(
                    f"Unsupported or unrecognized file format: "
                    f"{detection_result.detected_format.value}"
                )

            if detection_result.is_extension_mismatch:
                errors.append("File extension does not match the detected file format.")

            if (
                not errors
                and detection_result.detected_format.value in ZIP_BASED_FORMATS
            ):
                try:
                    with zipfile.ZipFile(file_path, "r") as archive:
                        corrupted_file = archive.testzip()

                        if corrupted_file is not None:
                            errors.append(
                                f"Corrupted content found inside archive: "
                                f"{corrupted_file}"
                            )

                except zipfile.BadZipFile:
                    errors.append("File contains an invalid or corrupted ZIP archive.")

        except OSError as exc:
            errors.append(f"Unable to access file: {exc}")

    if errors:
        status = FileStatus.INVALID
    else:
        status = FileStatus.VALID

    return FileValidationResult(
        file_id=file_id,
        is_valid=not errors,
        status=status,
        errors=errors,
        warnings=warnings,
    )
