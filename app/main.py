import logging

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, Depends
from fastapi.openapi.utils import get_openapi
from app.input_layer.schemas import RFQPackage
from app.input_layer.upload import ingest_package
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.connection import get_db
from app.db.repositories.package import save_package_records

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="RFQ Analyzer API",
    description="API for RFQ package ingestion and document management.",
    version="0.1.0",
)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    request_schema = openapi_schema["components"]["schemas"][
        "Body_upload_package_api_v1_packages_upload_post"
    ]

    request_schema["properties"]["files"] = {
        "type": "array",
        "items": {
            "type": "string",
            "format": "binary",
        },
        "title": "Files",
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

@app.get("/health", tags=["Health"])
async def health_check():
    """Check whether the API is running."""
    return {
        "status": "healthy",
        "message": "RFQ Analyzer API is running.",
    }


@app.post(
    "/api/v1/packages/upload",
    response_model=RFQPackage,
    tags=["Package Ingestion"],
    summary="Upload an RFQ package",
)
async def upload_package(
    package_name: str = Form(..., min_length=1, max_length=200),
    files: list[UploadFile] = File(...),
    session: AsyncSession = Depends(get_db),
):
    """
    Upload one or multiple files, or a ZIP containing an RFQ package.

    The ingestion pipeline stores files, validates them,
    extracts metadata, and generates a package manifest.
    """

    try:
        package = await ingest_package(
            files=files,
            package_name=package_name.strip(),
        )
        await save_package_records(session=session, package=package)
        await session.commit()

        return package

    except ValueError as exc:
        await session.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        await session.rollback()
        logger.exception("RFQ package ingestion failed.")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during package ingestion.",
        ) from exc

    finally:
        for uploaded_file in files:
            await uploaded_file.close()
