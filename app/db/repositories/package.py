from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.file import File
from app.db.models.package import RFQPackage as RFQPackageModel
from app.db.models.processing_job import (
    ProcessingJob,
    ProcessingJobStatus,
)
from app.input_layer.schemas import (
    IngestionStatus,
    RFQPackage as RFQPackageSchema,
)


async def save_package_records(
    session: AsyncSession,
    package: RFQPackageSchema,
) -> RFQPackageModel:
    """Persist an ingested RFQ package and its related records."""

    db_package = RFQPackageModel(
        package_id=package.package_id,
        package_name=package.package_name,
        original_archive_name=package.original_archive_name,
        status=package.status,
        created_at=package.created_at,
        updated_at=package.updated_at,
    )

    db_files = [
        File(
            file_id=file.file_id,
            package_id=package.package_id,
            original_filename=file.original_filename,
            relative_path=file.relative_path,
            extension=file.extension,
            detected_format=file.detected_format,
            mime_type=file.mime_type,
            size_bytes=file.size_bytes,
            sha256=file.sha256,
            status=file.status,
            uploaded_at=file.uploaded_at,
        )
        for file in package.files
    ]

    job_status = (
        ProcessingJobStatus.COMPLETED
        if package.status in {IngestionStatus.INGESTED, IngestionStatus.PARTIAL}
        else ProcessingJobStatus.FAILED
    )


    processing_job = ProcessingJob(
        package_id=package.package_id,
        status=job_status,
        started_at=package.created_at,
        completed_at=package.updated_at,
    )

    db_package.files = db_files
    db_package.processing_jobs = [processing_job]

    session.add(db_package)

    # Send pending INSERT statements to the database.
    # The caller is responsible for committing the transaction.
    await session.flush()

    return db_package
