from datetime import timezone

from fastapi import APIRouter

from backend.database import invoices, validation_results


router = APIRouter(tags=["Reports"])


@router.get("/dashboard")
def dashboard():

    all_invoices = list(invoices.find({}, {"raw_text": 0, "history": 0}).sort("_id", 1))

    counts = {
        "PENDING": 0, "PROCESSING": 0, "DUPLICATE": 0, "APPROVAL_READY": 0,
        "NEEDS_REVIEW": 0, "DISPUTED": 0, "APPROVED": 0
    }

    # Count each vendor + invoice number only once, so duplicates
    # do not inflate the billed amount.
    unique_totals = {}

    for invoice in all_invoices:
        counts[invoice["status"]] += 1
        key = (invoice["vendor_name"], invoice["invoice_number"])
        unique_totals.setdefault(key, invoice["total_amount"])

    amounts = {
        "confirmed_disputed_amount": 0,
        "potential_disputed_amount": 0,
        "sla_credit": 0,
        "gst_undercharge": 0,
        "duplicate_exposure": 0
    }

    for analysis in validation_results.find({}, {"financial_summary": 1}):
        for key in amounts:
            amounts[key] += analysis["financial_summary"][key]

    recent = all_invoices[-5:][::-1]
    for invoice in recent:
        invoice["_id"] = str(invoice["_id"])

    return {
        "total_submissions": len(all_invoices),
        "unique_invoices": len(unique_totals),
        "pending": counts["PENDING"],
        "approval_ready": counts["APPROVAL_READY"],
        "approved": counts["APPROVED"],
        "duplicate": counts["DUPLICATE"],
        "disputed": counts["DISPUTED"],
        "needs_review": counts["NEEDS_REVIEW"],
        "total_billed_amount": round(sum(unique_totals.values()), 2),
        **{key: round(value, 2) for key, value in amounts.items()},
        "recent_invoices": recent
    }


@router.get("/disputes")
def disputes():

    records = list(invoices.find(
        {"status": {"$in": ["DISPUTED", "NEEDS_REVIEW"]}},
        {"raw_text": 0, "history": 0}
    ).sort("_id", -1))

    for record in records:

        record["_id"] = str(record["_id"])
        record["dispute_raised_by_user"] = record.get("dispute") is not None

        analysis = validation_results.find_one({"invoice_id": record["_id"]}) or {}
        record["failed_rules"] = [
            f["rule"] for f in analysis.get("findings", []) if f["status"] != "PASSED"
        ]

    return {"count": len(records), "disputes": records}


@router.get("/audit-logs")
def audit_logs():

    logs = []

    for invoice in invoices.find({}, {"invoice_number": 1, "uploaded_at": 1, "history": 1}):

        entries = [{"action": "UPLOADED", "user": "Accounts Payable user",
                    "details": None, "timestamp": invoice["uploaded_at"]}]
        entries += invoice.get("history", [])

        for number, entry in enumerate(entries):
            logs.append({
                **entry,
                "_id": f"{invoice['_id']}-{number}",
                "invoice_number": invoice["invoice_number"],
                # Stored times are UTC; MongoDB returns them without a timezone.
                "timestamp": entry["timestamp"].replace(tzinfo=timezone.utc)
            })

    logs.sort(key=lambda log: log["timestamp"], reverse=True)

    return logs
