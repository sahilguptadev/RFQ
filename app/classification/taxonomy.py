"""Document taxonomy for RFQ packages.

The classifier predicts a ``DocumentCategory``. The ``DocumentFamily`` is
always derived from the category through ``CATEGORY_REGISTRY`` and is never
predicted separately, so the two can never disagree.

Category descriptions are used in LLM classification prompts and in the
review UI.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType


class DocumentFamily(StrEnum):
    """High-level document groups.

    Used for grouping, fallback extractors and package completeness checks.
    """

    COMMERCIAL = "COMMERCIAL"
    TECHNICAL = "TECHNICAL"
    QUANTITIES = "QUANTITIES"
    PRICING = "PRICING"
    DRAWINGS_MODELS = "DRAWINGS_MODELS"
    QUALITY = "QUALITY"
    SUPPLIER_RESPONSE = "SUPPLIER_RESPONSE"
    PROJECT_LOGISTICS = "PROJECT_LOGISTICS"
    SUPPORTING = "SUPPORTING"
    UNKNOWN = "UNKNOWN"


class DocumentCategory(StrEnum):
    """Fine-grained document types predicted by the classifier."""

    # A. Commercial and procurement
    RFQ_INVITATION = "RFQ_INVITATION"
    INSTRUCTIONS_TO_BIDDERS = "INSTRUCTIONS_TO_BIDDERS"
    COMMERCIAL_TERMS = "COMMERCIAL_TERMS"
    CONTRACT_DRAFT = "CONTRACT_DRAFT"
    NDA = "NDA"
    BID_SECURITY_FORMS = "BID_SECURITY_FORMS"

    # B. Technical requirements
    TECHNICAL_SPECIFICATION = "TECHNICAL_SPECIFICATION"
    SCOPE_OF_WORK = "SCOPE_OF_WORK"
    DATASHEET = "DATASHEET"
    MATERIAL_REQUISITION = "MATERIAL_REQUISITION"
    STANDARDS_AND_CODES = "STANDARDS_AND_CODES"

    # C. Quantities and BOM
    BOM = "BOM"
    BOQ = "BOQ"
    MTO = "MTO"
    SPARE_PARTS_LIST = "SPARE_PARTS_LIST"

    # D. Pricing
    PRICE_SCHEDULE = "PRICE_SCHEDULE"

    # E. Drawings and models
    DRAWING_GA = "DRAWING_GA"
    DRAWING_DETAIL = "DRAWING_DETAIL"
    DRAWING_PID = "DRAWING_PID"
    DRAWING_ELECTRICAL = "DRAWING_ELECTRICAL"
    DRAWING_LAYOUT = "DRAWING_LAYOUT"
    MODEL_3D = "MODEL_3D"

    # F. Quality and compliance
    QA_QC_REQUIREMENTS = "QA_QC_REQUIREMENTS"
    ITP = "ITP"
    TEST_PROCEDURE = "TEST_PROCEDURE"
    CERTIFICATION_REQUIREMENTS = "CERTIFICATION_REQUIREMENTS"
    PPAP_FAI = "PPAP_FAI"
    HSE_REQUIREMENTS = "HSE_REQUIREMENTS"

    # G. Supplier response templates
    SUPPLIER_RESPONSE_FORM = "SUPPLIER_RESPONSE_FORM"
    COMPLIANCE_MATRIX = "COMPLIANCE_MATRIX"
    DEVIATION_REGISTER = "DEVIATION_REGISTER"
    VENDOR_QUESTIONNAIRE = "VENDOR_QUESTIONNAIRE"

    # H. Project and logistics
    DELIVERY_SCHEDULE = "DELIVERY_SCHEDULE"
    PACKING_SHIPPING_INSTRUCTIONS = "PACKING_SHIPPING_INSTRUCTIONS"
    VDRL = "VDRL"

    # I. Supporting
    ADDENDUM_CLARIFICATION = "ADDENDUM_CLARIFICATION"
    CORRESPONDENCE = "CORRESPONDENCE"
    REFERENCE_CATALOG = "REFERENCE_CATALOG"
    PHOTO_IMAGE = "PHOTO_IMAGE"
    README_INDEX = "README_INDEX"

    # Z. Unknown
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True, slots=True)
class CategoryInfo:
    """Static metadata for one document category."""

    family: DocumentFamily
    label: str
    description: str


_F = DocumentFamily
_C = DocumentCategory

_REGISTRY: dict[DocumentCategory, CategoryInfo] = {
    # A. Commercial and procurement
    _C.RFQ_INVITATION: CategoryInfo(
        _F.COMMERCIAL,
        "RFQ / Invitation",
        "Request for quotation or invitation to bid: buyer, RFQ number, "
        "scope summary, submission deadline and bid contacts.",
    ),
    _C.INSTRUCTIONS_TO_BIDDERS: CategoryInfo(
        _F.COMMERCIAL,
        "Instructions to Bidders",
        "Rules for preparing and submitting the bid: format, required "
        "submittals, evaluation criteria and bid validity.",
    ),
    _C.COMMERCIAL_TERMS: CategoryInfo(
        _F.COMMERCIAL,
        "Commercial Terms & Conditions",
        "Commercial terms and conditions: payment, delivery terms or "
        "Incoterms, warranty, penalties or liquidated damages, general or "
        "special conditions.",
    ),
    _C.CONTRACT_DRAFT: CategoryInfo(
        _F.COMMERCIAL,
        "Contract / PO Template",
        "Draft contract, purchase order or agreement template the supplier "
        "will sign if awarded.",
    ),
    _C.NDA: CategoryInfo(
        _F.COMMERCIAL,
        "NDA",
        "Non-disclosure or confidentiality agreement.",
    ),
    _C.BID_SECURITY_FORMS: CategoryInfo(
        _F.COMMERCIAL,
        "Bid Security Forms",
        "Bid bond, performance guarantee or bank guarantee formats.",
    ),
    # B. Technical requirements
    _C.TECHNICAL_SPECIFICATION: CategoryInfo(
        _F.TECHNICAL,
        "Technical Specification",
        "Technical requirements for the equipment, material or service: "
        "design, materials, performance and applicable standards, usually "
        "written as 'shall' clauses.",
    ),
    _C.SCOPE_OF_WORK: CategoryInfo(
        _F.TECHNICAL,
        "Scope of Work",
        "Description of the work and supply boundaries: what is included, "
        "excluded, and the interfaces.",
    ),
    _C.DATASHEET: CategoryInfo(
        _F.TECHNICAL,
        "Datasheet",
        "Structured key-value sheet of design and operating parameters for an "
        "item, e.g. flow, pressure, temperature, materials, ratings.",
    ),
    _C.MATERIAL_REQUISITION: CategoryInfo(
        _F.TECHNICAL,
        "Material Requisition",
        "Material requisition listing the items to purchase, with references "
        "to specifications, datasheets and drawings.",
    ),
    _C.STANDARDS_AND_CODES: CategoryInfo(
        _F.TECHNICAL,
        "Standards & Codes",
        "List or extract of applicable codes and standards, e.g. API, ASME, ISO, IEC.",
    ),
    # C. Quantities and BOM
    _C.BOM: CategoryInfo(
        _F.QUANTITIES,
        "Bill of Materials",
        "Bill of materials: parts or components with item numbers, "
        "descriptions, quantities and materials.",
    ),
    _C.BOQ: CategoryInfo(
        _F.QUANTITIES,
        "Bill of Quantities",
        "Bill of quantities: work or supply items with units and quantities, "
        "typically for construction or installation.",
    ),
    _C.MTO: CategoryInfo(
        _F.QUANTITIES,
        "Material Take-Off",
        "Material take-off: quantities of bulk materials derived from "
        "drawings, e.g. pipe, fittings, structural steel, cable.",
    ),
    _C.SPARE_PARTS_LIST: CategoryInfo(
        _F.QUANTITIES,
        "Spare Parts List",
        "Spare parts list for commissioning, start-up or operation.",
    ),
    # D. Pricing
    _C.PRICE_SCHEDULE: CategoryInfo(
        _F.PRICING,
        "Price Schedule",
        "Price schedule or pricing form where the supplier enters unit "
        "prices, totals and currency.",
    ),
    # E. Drawings and models
    _C.DRAWING_GA: CategoryInfo(
        _F.DRAWINGS_MODELS,
        "General Arrangement Drawing",
        "General arrangement or outline drawing showing overall layout, main "
        "dimensions, nozzles and interfaces.",
    ),
    _C.DRAWING_DETAIL: CategoryInfo(
        _F.DRAWINGS_MODELS,
        "Detail / Assembly Drawing",
        "Part, detail or assembly drawing for manufacturing, with dimensions, "
        "tolerances and a title block.",
    ),
    _C.DRAWING_PID: CategoryInfo(
        _F.DRAWINGS_MODELS,
        "P&ID",
        "Piping and instrumentation diagram (P&ID) or process flow diagram.",
    ),
    _C.DRAWING_ELECTRICAL: CategoryInfo(
        _F.DRAWINGS_MODELS,
        "Electrical Drawing",
        "Electrical drawing: single-line diagram, schematic, wiring or "
        "control diagram.",
    ),
    _C.DRAWING_LAYOUT: CategoryInfo(
        _F.DRAWINGS_MODELS,
        "Layout Drawing",
        "Layout or plot plan: equipment placement, foundations, baseplates or "
        "site arrangement.",
    ),
    _C.MODEL_3D: CategoryInfo(
        _F.DRAWINGS_MODELS,
        "3D Model",
        "3D CAD model, e.g. STEP, IGES or STL.",
    ),
    # F. Quality and compliance
    _C.QA_QC_REQUIREMENTS: CategoryInfo(
        _F.QUALITY,
        "QA/QC Requirements",
        "Quality assurance and quality control requirements for the supply.",
    ),
    _C.ITP: CategoryInfo(
        _F.QUALITY,
        "Inspection & Test Plan",
        "Inspection and test plan: inspection activities with hold, witness "
        "and review points.",
    ),
    _C.TEST_PROCEDURE: CategoryInfo(
        _F.QUALITY,
        "Test Procedure",
        "Test procedure, e.g. factory acceptance test (FAT), site acceptance "
        "test (SAT), performance or hydrostatic test.",
    ),
    _C.CERTIFICATION_REQUIREMENTS: CategoryInfo(
        _F.QUALITY,
        "Certification Requirements",
        "Required certificates and compliance, e.g. material test "
        "certificates (EN 10204 3.1), CE, ATEX.",
    ),
    _C.PPAP_FAI: CategoryInfo(
        _F.QUALITY,
        "PPAP / First Article Inspection",
        "Production part approval process (PPAP) or first article inspection "
        "(FAI) requirements.",
    ),
    _C.HSE_REQUIREMENTS: CategoryInfo(
        _F.QUALITY,
        "HSE Requirements",
        "Health, safety and environmental requirements for the supplier.",
    ),
    # G. Supplier response templates
    _C.SUPPLIER_RESPONSE_FORM: CategoryInfo(
        _F.SUPPLIER_RESPONSE,
        "Supplier Response Form",
        "Form the supplier must complete and return with the bid, e.g. "
        "bidder information or declarations.",
    ),
    _C.COMPLIANCE_MATRIX: CategoryInfo(
        _F.SUPPLIER_RESPONSE,
        "Compliance Matrix",
        "Clause-by-clause matrix where the supplier states compliance with "
        "each requirement.",
    ),
    _C.DEVIATION_REGISTER: CategoryInfo(
        _F.SUPPLIER_RESPONSE,
        "Deviation Register",
        "Register where the supplier lists deviations or exceptions to the "
        "requirements.",
    ),
    _C.VENDOR_QUESTIONNAIRE: CategoryInfo(
        _F.SUPPLIER_RESPONSE,
        "Vendor Questionnaire",
        "Supplier qualification or prequalification questionnaire.",
    ),
    # H. Project and logistics
    _C.DELIVERY_SCHEDULE: CategoryInfo(
        _F.PROJECT_LOGISTICS,
        "Delivery Schedule",
        "Required delivery dates, milestones or project schedule.",
    ),
    _C.PACKING_SHIPPING_INSTRUCTIONS: CategoryInfo(
        _F.PROJECT_LOGISTICS,
        "Packing & Shipping Instructions",
        "Packing, marking, preservation and shipping instructions.",
    ),
    _C.VDRL: CategoryInfo(
        _F.PROJECT_LOGISTICS,
        "Vendor Document Requirements List",
        "List of documents the supplier must submit, with document codes and "
        "due dates.",
    ),
    # I. Supporting
    _C.ADDENDUM_CLARIFICATION: CategoryInfo(
        _F.SUPPORTING,
        "Addendum / Clarification",
        "Addendum, revision notice or clarification/Q&A that changes or "
        "supersedes earlier RFQ documents.",
    ),
    _C.CORRESPONDENCE: CategoryInfo(
        _F.SUPPORTING,
        "Correspondence",
        "Cover emails, letters or meeting minutes.",
    ),
    _C.REFERENCE_CATALOG: CategoryInfo(
        _F.SUPPORTING,
        "Reference Catalog",
        "Reference material such as product catalogs, brochures or manuals.",
    ),
    _C.PHOTO_IMAGE: CategoryInfo(
        _F.SUPPORTING,
        "Photo / Image",
        "Photographs or images that are not drawings (no title block).",
    ),
    _C.README_INDEX: CategoryInfo(
        _F.SUPPORTING,
        "Package Index / Readme",
        "Package index, transmittal or readme listing the package contents.",
    ),
    # Z. Unknown
    _C.UNKNOWN: CategoryInfo(
        _F.UNKNOWN,
        "Unknown",
        "Document whose type cannot be determined with sufficient confidence.",
    ),
}

# Fail fast at import time if a category was added without registry metadata.
_missing = set(DocumentCategory) - set(_REGISTRY)
if _missing:
    raise RuntimeError(f"Categories missing from taxonomy registry: {sorted(_missing)}")

CATEGORY_REGISTRY: Mapping[DocumentCategory, CategoryInfo] = MappingProxyType(_REGISTRY)


def get_category_info(category: DocumentCategory) -> CategoryInfo:
    """Return the static metadata for a category."""

    return CATEGORY_REGISTRY[category]


def get_family(category: DocumentCategory) -> DocumentFamily:
    """Return the family a category belongs to."""

    return CATEGORY_REGISTRY[category].family


def get_categories_for_family(family: DocumentFamily) -> list[DocumentCategory]:
    """Return all categories of a family, in declaration order."""

    return [
        category
        for category, info in CATEGORY_REGISTRY.items()
        if info.family == family
    ]
