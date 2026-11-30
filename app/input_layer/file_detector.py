import mimetypes
import zipfile
from pathlib import Path

from app.input_layer.schemas import FileDetectionResult, FileFormat

# Extensions supported by our input layer
EXTENSION_FORMAT_MAP = {
    ".pdf": FileFormat.PDF,
    ".doc": FileFormat.DOC,
    ".docx": FileFormat.DOCX,
    ".pptx": FileFormat.PPTX,
    ".xlsx": FileFormat.XLSX,
    ".xls": FileFormat.XLS,
    ".csv": FileFormat.CSV,
    ".txt": FileFormat.TXT,
    ".png": FileFormat.PNG,
    ".jpg": FileFormat.JPG,
    ".jpeg": FileFormat.JPEG,
    ".tif": FileFormat.TIFF,
    ".tiff": FileFormat.TIFF,
    ".dxf": FileFormat.DXF,
    ".dwg": FileFormat.DWG,
    ".step": FileFormat.STEP,
    ".stp": FileFormat.STP,
    ".iges": FileFormat.IGES,
    ".igs": FileFormat.IGS,
    ".stl": FileFormat.STL,
    ".zip": FileFormat.ZIP,
}


def _detect_zip_based_format(file_path: Path) -> FileFormat:
    """Identify Office documents inside ZIP containers."""

    try:
        with zipfile.ZipFile(file_path) as archive:
            names = set(archive.namelist())

            if "[Content_Types].xml" not in names:
                return FileFormat.ZIP

            if "word/document.xml" in names:
                return FileFormat.DOCX

            if "xl/workbook.xml" in names:
                return FileFormat.XLSX

            if "ppt/presentation.xml" in names:
                return FileFormat.PPTX

            return FileFormat.ZIP

    except (zipfile.BadZipFile, OSError):
        return FileFormat.ZIP


OLE_SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

# Legacy Office files are OLE containers. The directory stores each stream
# name as UTF-16LE, so the main stream name identifies the application.
_OLE_STREAM_FORMATS = (
    ("WordDocument", FileFormat.DOC),
    ("Workbook", FileFormat.XLS),
    ("Book", FileFormat.XLS),
)


def _detect_ole_format(file_path: Path) -> FileFormat:
    """Identify legacy Office files (DOC/XLS) by their OLE stream names.

    Returns UNKNOWN when the container type cannot be determined.
    """

    try:
        with file_path.open("rb") as file:
            content = file.read()
    except OSError:
        return FileFormat.UNKNOWN

    for stream_name, file_format in _OLE_STREAM_FORMATS:
        encoded = stream_name.encode("utf-16-le")
        # Directory entries are NUL-terminated, which stops "Book" from
        # matching inside "Workbook" or other longer names.
        if encoded + b"\x00\x00" in content:
            return file_format

    return FileFormat.UNKNOWN


def _detect_content_format(file_path: Path) -> FileFormat:
    """Identify format using file signatures and content."""

    try:
        with file_path.open("rb") as file:
            header = file.read(512)

    except OSError:
        return FileFormat.UNKNOWN

    if not header:
        return FileFormat.UNKNOWN

    # PDF
    if header.startswith(b"%PDF-"):
        return FileFormat.PDF

    # PNG
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return FileFormat.PNG

    # JPEG
    if header.startswith(b"\xff\xd8\xff"):
        return FileFormat.JPEG

    # TIFF
    if header.startswith((b"II*\x00", b"MM\x00*")):
        return FileFormat.TIFF

    # ZIP-based formats: DOCX, XLSX or ZIP
    if header.startswith(b"PK\x03\x04"):
        try:
            return _detect_zip_based_format(file_path)
        except (zipfile.BadZipFile, OSError):
            return FileFormat.ZIP

    # Older Microsoft Office files use the OLE compound format. The exact
    # type is read from stream names; UNKNOWN if it cannot be determined.
    if header.startswith(OLE_SIGNATURE):
        return _detect_ole_format(file_path)

    # STEP / STP
    text_header = header.decode("ascii", errors="ignore").lstrip()

    # Binary DXF
    if header.startswith(b"AutoCAD Binary DXF"):
        return FileFormat.DXF

    # ASCII DXF: first group code is "0", followed by "SECTION"
    # (strip() tolerates padded codes like "  0" and CRLF line endings)
    first_lines = [line.strip() for line in text_header.splitlines()[:2]]
    if first_lines == ["0", "SECTION"]:
        return FileFormat.DXF


    if text_header.startswith("ISO-10303-21;"):
        return FileFormat.STEP

    # IGES / IGS: standard IGES files have S/G/D/P/T section markers
    # in fixed-width records, with the terminating T record.
    if len(header) >= 80 and header[72:73] == b"S":
        return FileFormat.IGES

    # ASCII STL
    if text_header.lower().startswith("solid "):
        return FileFormat.STL

    return FileFormat.UNKNOWN


def detect_file_format(file_path: str | Path) -> FileDetectionResult:
    """Detect a file's actual format and compare it with its extension."""

    path = Path(file_path)

    extension = path.suffix.lower()

    expected_format = EXTENSION_FORMAT_MAP.get(
        extension,
        FileFormat.UNKNOWN,
    )

    detected_format = _detect_content_format(path)

    # CSV and TXT are text formats without reliable magic signatures.
    # Use extension as a fallback, not as verified content detection.
    if detected_format == FileFormat.UNKNOWN and expected_format in {
        FileFormat.CSV,
        FileFormat.TXT,
    }:
        detected_format = expected_format

    # Legacy DOC/XLS files are OLE containers, which also cover other formats.
    # If the stream names were inconclusive, trust the extension.
    if detected_format == FileFormat.UNKNOWN and expected_format in {
        FileFormat.DOC,
        FileFormat.XLS,
    }:
        try:
            with path.open("rb") as file:
                header = file.read(8)

            if header == OLE_SIGNATURE:
                detected_format = expected_format
        except OSError:
            pass

    # DWG is a binary format with a recognizable version header.
    if detected_format == FileFormat.UNKNOWN and expected_format == FileFormat.DWG:
        try:
            with path.open("rb") as file:
                header = file.read(6)

            if header.startswith(b"AC10"):
                detected_format = FileFormat.DWG
        except OSError:
            pass

    mime_type, _ = mimetypes.guess_type(path.name)

    is_supported = detected_format in {
        FileFormat.PDF,
        FileFormat.DOC,
        FileFormat.DOCX,
        FileFormat.PPTX,
        FileFormat.XLSX,
        FileFormat.XLS,
        FileFormat.CSV,
        FileFormat.TXT,
        FileFormat.PNG,
        FileFormat.JPG,
        FileFormat.JPEG,
        FileFormat.TIFF,
        FileFormat.DXF,
        FileFormat.DWG,
        FileFormat.STEP,
        FileFormat.STP,
        FileFormat.IGES,
        FileFormat.IGS,
        FileFormat.STL,
        FileFormat.ZIP,
    }

    # Different extensions that mean the same format
    _ALIASES = {
        FileFormat.STP: FileFormat.STEP,
        FileFormat.IGS: FileFormat.IGES,
        FileFormat.JPG: FileFormat.JPEG,
    }
    canonical_expected = _ALIASES.get(expected_format, expected_format)
    canonical_detected = _ALIASES.get(detected_format, detected_format)

    is_extension_mismatch = (
        canonical_expected != FileFormat.UNKNOWN
        and canonical_detected != FileFormat.UNKNOWN
        and canonical_expected != canonical_detected
    )


    return FileDetectionResult(
        extension=extension,
        detected_format=detected_format,
        mime_type=mime_type,
        is_extension_mismatch=is_extension_mismatch,
        is_supported=is_supported,
    )
