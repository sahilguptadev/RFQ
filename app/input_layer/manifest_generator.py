from pathlib import Path

from app.input_layer.schemas import PackageManifest, RFQPackage

MANIFEST_FILENAME = "dataset_manifest.json"


def build_package_manifest(package: RFQPackage) -> PackageManifest:
    """Build a manifest from an RFQ package."""

    return PackageManifest(
        package_id=package.package_id,
        package_name=package.package_name,
        original_archive_name=package.original_archive_name,
        status=package.status,
        total_files=package.total_files,
        files=package.files,
    )


def save_package_manifest(
    manifest: PackageManifest,
    package_dir: str | Path,
) -> Path:
    """Save the package manifest as a JSON file."""

    directory = Path(package_dir).resolve()

    if not directory.is_dir():
        raise FileNotFoundError(f"Package directory does not exist: {directory}")

    manifest_path = directory / MANIFEST_FILENAME
    temporary_path = directory / f"{MANIFEST_FILENAME}.tmp"

    try:
        json_content = manifest.model_dump_json(indent=4)

        temporary_path.write_text(
            json_content,
            encoding="utf-8",
        )

        temporary_path.replace(manifest_path)

        return manifest_path

    except OSError:
        temporary_path.unlink(missing_ok=True)
        raise
