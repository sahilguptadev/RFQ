from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class IngestionStatus(StrEnum):
    RECEIVED = "RECEIVED"
    EXTRACTING = "EXTRACTING"
    VALIDATING = "VALIDATING"
    INGESTED = "INGESTED"
    PARTIAL = 'PARTIAL'
    FAILED = "FAILED"


class FileStatus(StrEnum):
    PENDING = "PENDING"
    VALID = "VALID"
    INVALID = "INVALID"
    UNSUPPORTED = "UNSUPPORTED"


class FileFormat(StrEnum):
    PDF = "PDF"
    DOC = "DOC"
    DOCX = "DOCX"
    PPTX = "PPTX"
    XLSX = "XLSX"
    XLS = "XLS"
    CSV = "CSV"
    TXT = "TXT"
    PNG = "PNG"
    JPG = "JPG"
    JPEG = "JPEG"
    TIFF = "TIFF"
    DXF = "DXF"
    DWG = "DWG"
    STEP = "STEP"
    STP = "STP"
    IGES = "IGES"
    IGS = "IGS"
    STL = "STL"
    ZIP = "ZIP"
    UNKNOWN = "UNKNOWN"


class FileMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file_id: UUID = Field(default_factory=uuid4)
    original_filename: str
    relative_path: str
    extension: str
    detected_format: FileFormat = FileFormat.UNKNOWN
    mime_type: str | None = None

    size_bytes: int = Field(ge=0)

    sha256: str | None = None

    status: FileStatus = FileStatus.PENDING

    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class FileValidationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    file_id: UUID

    is_valid: bool

    status: FileStatus

    errors: list[str] = Field(default_factory=list)

    warnings: list[str] = Field(default_factory=list)


# ============================================================
# 4. RFQ PACKAGE
# ============================================================


class RFQPackage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    package_id: UUID = Field(default_factory=uuid4)

    package_name: str

    original_archive_name: str | None = None

    status: IngestionStatus = IngestionStatus.RECEIVED

    files: list[FileMetadata] = Field(default_factory=list)

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @property
    def total_files(self) -> int:
        return len(self.files)


# ============================================================
# 5. PACKAGE MANIFEST
# ============================================================


class PackageManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str = "1.0"

    package_id: UUID

    package_name: str

    original_archive_name: str | None = None

    status: IngestionStatus

    total_files: int

    files: list[FileMetadata]

    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class FileDetectionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    extension: str
    detected_format: FileFormat
    mime_type: str | None = None

    is_extension_mismatch: bool = False
    is_supported: bool = False
