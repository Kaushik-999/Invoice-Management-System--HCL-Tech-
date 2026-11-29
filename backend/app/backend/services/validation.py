from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException

from backend.database import invoices, validation_results
from backend.services.matching import match_invoice
from backend.services.ai_service import generate_ai_analysis

from backend.validators import result
from backend.models import ValidationResult
from backend.validators.fuel import validate_fuel
from backend.validators.price import validate_price
from backend.validators.quantity import validate_quantity
from backend.validators.charges import validate_charges
from backend.validators.gst import validate_gst
from backend.validators.total import validate_total
from backend.validators.sla import validate_sla


def now():
    return datetime.now(timezone.utc)


def get_invoice(invoice_id):

    if not ObjectId.is_valid(invoice_id):
        raise HTTPException(400, "Invalid invoice id")

    invoice = invoices.find_one({"_id": ObjectId(invoice_id)}, {"raw_text": 0})

    if invoice is None:
        raise HTTPException(404, "Invoice not found")

    return invoice


def find_earlier_copy(invoice):
    # An earlier upload of the same file or the same vendor + invoice number.
    # Checked again here so two uploads at the same time cannot both be paid.
    return invoices.find_one({
        "_id": {"$lt": invoice["_id"]},
        "$or": [
            {"file_hash": invoice["file_hash"]},
            {"vendor_name": invoice["vendor_name"],
             "invoice_number": invoice["invoice_number"]}
        ]
    })


def run_validators(invoice, company_record, contract):
    return [
        validate_quantity(invoice, company_record, contract),
        validate_price(invoice, company_record, contract),
        validate_fuel(invoice, contract),
        validate_charges(invoice, company_record, contract),
        validate_gst(invoice, contract),
        validate_total(invoice),
        validate_sla(invoice, company_record, contract)
    ]


def calculate_totals(invoice, findings, is_duplicate):
    # Keep each kind of amount separate. Nothing is added together twice.
    totals = {
        "billed_total": invoice["total_amount"],
        "confirmed_disputed_amount": 0,
        "potential_disputed_amount": 0,
        "potential_amount_unknown": False,
        "sla_credit": 0,
        "gst_undercharge": 0,
        "duplicate_exposure": invoice["total_amount"] if is_duplicate else 0
    }

    for finding in findings:

        totals["confirmed_disputed_amount"] += finding["disputed_amount"]

        if finding["potential_disputed_amount"] is None:
            totals["potential_amount_unknown"] = True
        else:
            totals["potential_disputed_amount"] += finding["potential_disputed_amount"]

        totals["sla_credit"] += finding["evidence"].get("sla_credit", 0)
        totals["gst_undercharge"] += finding["evidence"].get("gst_undercharge", 0)

    for key, value in totals.items():
        if isinstance(value, float):
            totals[key] = round(value, 2)

    return totals


def decide(findings, is_duplicate):

    if is_duplicate:
        return "DUPLICATE", "This invoice was already submitted. It must not be paid again."

    review = [f["rule"] for f in findings if f["status"] == "NEEDS_REVIEW"]
    failed = [f["rule"] for f in findings if f["status"] == "FAILED"]

    if review:
        reason = "Missing or unverified evidence: " + ", ".join(review) + "."
        if failed:
            reason += " Confirmed problems: " + ", ".join(failed) + "."
        return "NEEDS_REVIEW", reason

    if failed:
        return "DISPUTED", "Confirmed problems: " + ", ".join(failed) + "."

    return "APPROVAL_READY", "All checks passed."


def build_analysis(invoice):

    earlier = find_earlier_copy(invoice)
    match = match_invoice(invoice)

    if earlier:
        findings = [result(
            "DUPLICATE_CHECK", "FAILED",
            "An earlier submission of this invoice exists.",
            evidence={"original_invoice_id": str(earlier["_id"])}
        )]

    elif not match["matched"]:
        findings = [result(
            "THREE_WAY_MATCH", "NEEDS_REVIEW", match["reason"],
            potential=None,
            missing=["Matching purchase order, shipment record and contract"]
        )]

    else:
        findings = run_validators(invoice, match["company_record"], match["contract"])

    status, reason = decide(findings, earlier is not None)

    company_record = match["company_record"] or {}

    return {
        "invoice_id": str(invoice["_id"]),
        "invoice_number": invoice["invoice_number"],
        "vendor_name": invoice["vendor_name"],
        "recommended_status": status,
        "decision_reason": reason,
        "findings": findings,
        "financial_summary": calculate_totals(invoice, findings, earlier is not None),
        "missing_documents": [doc for f in findings for doc in f["missing_documents"]],
        "purchase_order": company_record.get("purchase_order"),
        "shipment": company_record.get("shipment"),
        "record_note": company_record.get("record_note"),
        "contract": match["contract"],
        "analyzed_at": now()
    }


def add_history(invoice_id, action, user, details=None):
    invoices.update_one(
        {"_id": invoice_id},
        {"$push": {"history": {
            "action": action, "user": user, "details": details, "timestamp": now()
        }}}
    )


def analyze_invoice(invoice_id):

    invoice = get_invoice(invoice_id)
    old_status = invoice["status"]

    if old_status in ("PROCESSING", "APPROVED"):
        raise HTTPException(409, f"Invoice cannot be analysed while it is {old_status}")

    invoices.update_one({"_id": invoice["_id"]}, {"$set": {"status": "PROCESSING"}})

    try:
        analysis = build_analysis(invoice)

        # AI only explains. It never changes the numbers or the status.
        analysis["ai"] = generate_ai_analysis(invoice, analysis)

        # Check the document against the ValidationResult model before saving.
        analysis = ValidationResult(**analysis).model_dump()

        # One result per invoice, so re-analysis replaces instead of adding.
        validation_results.replace_one(
            {"invoice_id": analysis["invoice_id"]}, analysis, upsert=True
        )

        new_status = analysis["recommended_status"]

        # Keep a dispute the user already raised.
        if invoice.get("dispute") and new_status != "DUPLICATE":
            new_status = "DISPUTED"

        invoices.update_one({"_id": invoice["_id"]}, {"$set": {
            "status": new_status,
            "recommended_status": analysis["recommended_status"],
            "financial_summary": analysis["financial_summary"],
            "analyzed_at": analysis["analyzed_at"]
        }})

        add_history(invoice["_id"], "ANALYZED", "system",
                    f"Recommended: {analysis['recommended_status']}")

    except Exception:
        # Never leave the invoice stuck in PROCESSING.
        invoices.update_one({"_id": invoice["_id"]}, {"$set": {"status": old_status}})
        raise

    return get_analysis(invoice_id)


def get_analysis(invoice_id):

    analysis = validation_results.find_one({"invoice_id": invoice_id})

    if analysis is None:
        raise HTTPException(404, "Invoice has not been analysed yet")

    analysis["_id"] = str(analysis["_id"])
    return analysis


def change_status(invoice, new_status, action, user, comment, extra=None):

    invoices.update_one(
        {"_id": invoice["_id"]},
        {"$set": {"status": new_status, **(extra or {})}}
    )
    add_history(invoice["_id"], action, user, comment)

    updated = get_invoice(str(invoice["_id"]))
    updated["_id"] = str(updated["_id"])
    return updated


def approve_invoice(invoice_id, user, comment):

    invoice = get_invoice(invoice_id)
    status = invoice["status"]

    if status == "NEEDS_REVIEW" and not comment:
        raise HTTPException(400, "Add a comment to approve an invoice that needs review")

    if status not in ("APPROVAL_READY", "NEEDS_REVIEW"):
        raise HTTPException(409, f"An invoice with status {status} cannot be approved")

    if find_earlier_copy(invoice):
        raise HTTPException(409, "A duplicate invoice cannot be approved")

    return change_status(invoice, "APPROVED", "APPROVED", user, comment)


def raise_dispute(invoice_id, user, comment):

    invoice = get_invoice(invoice_id)
    status = invoice["status"]

    if status not in ("APPROVAL_READY", "NEEDS_REVIEW", "DISPUTED"):
        raise HTTPException(409, f"An invoice with status {status} cannot be disputed")

    dispute = {"raised_by": user, "raised_at": now(), "comment": comment}

    return change_status(invoice, "DISPUTED", "DISPUTE_RAISED", user, comment,
                         {"dispute": dispute})


def request_review(invoice_id, user, comment, requested_documents):

    invoice = get_invoice(invoice_id)
    status = invoice["status"]

    if status in ("PROCESSING", "APPROVED", "DUPLICATE"):
        raise HTTPException(409, f"An invoice with status {status} cannot be sent for review")

    review = {"comment": comment, "requested_documents": requested_documents}

    return change_status(invoice, "NEEDS_REVIEW", "REVIEW_REQUESTED", user, comment,
                         {"review_request": review})
