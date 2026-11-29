from fastapi import APIRouter, UploadFile, File, HTTPException

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
import hashlib

from backend.database import invoices
from backend.services.extraction import extract_invoice

from backend.services.duplicates import check_duplicate

from backend.services import validation
from backend.models import Invoice

from pydantic import BaseModel


router = APIRouter(
    prefix="/invoices",
    tags=["Invoices"]
)


BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload", status_code=201)
def upload_invoice(file: UploadFile = File(...)):

    # Step 1: Validate file extension

    if not file.filename or not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Step 2: Read file content

    content = file.file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="File exceeds 10 MB limit"
        )

    if not content.startswith(b"%PDF-"):

        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    # Step 3: Generate file hash

    file_hash = hashlib.sha256(content).hexdigest()

    # Step 4: Generate unique filename

    unique_filename = f"{uuid4().hex}.pdf"

    file_path = UPLOAD_DIR / unique_filename

    # Step 5: Save PDF

    file_path.write_bytes(content)

    # Step 6: Extract invoice details

    try:

        invoice = extract_invoice(file_path)

    except Exception:

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail="Unable to extract invoice information"
        )

    # Step 7: Add additional metadata

    invoice["file_name"] = file.filename

    invoice["stored_file_name"] = unique_filename

    invoice["file_hash"] = file_hash

    invoice["uploaded_at"] = datetime.now(timezone.utc)


    # Check for duplicate invoice

    duplicate_result = check_duplicate(invoice)

    invoice["duplicate_details"] = duplicate_result


    if duplicate_result["is_duplicate"]:

        invoice["status"] = "DUPLICATE"

    else:

        invoice["status"] = "PENDING"

    # Step 8: Check the document against the Invoice model, then insert

    invoice = Invoice(**invoice).model_dump()

    try:

        result = invoices.insert_one(invoice)

    except Exception:

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Unable to store invoice"
        )

    # Step 9: Convert ObjectId into string

    invoice["_id"] = str(result.inserted_id)

    # Step 10: Return response

    return {
        "message": "Invoice uploaded successfully",
        "invoice": invoice
    }


@router.get("")
def get_all_invoices():

    records = list(invoices.find({}, {"raw_text": 0}).sort("_id", -1))

    for record in records:

        record["_id"] = str(record["_id"])

    return {
        "count": len(records),
        "invoices": records
    }


# ---------- Invoice detail, analysis and user actions ----------

class ActionRequest(BaseModel):
    performed_by: str = "Accounts Payable user"
    comment: str | None = None
    requested_documents: list[str] = []


@router.get("/{invoice_id}")
def get_invoice(invoice_id: str):
    invoice = validation.get_invoice(invoice_id)
    invoice["_id"] = str(invoice["_id"])
    return invoice


@router.post("/{invoice_id}/analyze")
def analyze_invoice(invoice_id: str):
    return validation.analyze_invoice(invoice_id)


@router.get("/{invoice_id}/analysis")
def get_analysis(invoice_id: str):
    return validation.get_analysis(invoice_id)


@router.post("/{invoice_id}/approve")
def approve_invoice(invoice_id: str, body: ActionRequest = ActionRequest()):
    return validation.approve_invoice(invoice_id, body.performed_by, body.comment)


@router.post("/{invoice_id}/dispute")
def raise_dispute(invoice_id: str, body: ActionRequest = ActionRequest()):
    return validation.raise_dispute(invoice_id, body.performed_by, body.comment)


@router.post("/{invoice_id}/review")
def request_review(invoice_id: str, body: ActionRequest = ActionRequest()):
    return validation.request_review(
        invoice_id, body.performed_by, body.comment, body.requested_documents
    )
