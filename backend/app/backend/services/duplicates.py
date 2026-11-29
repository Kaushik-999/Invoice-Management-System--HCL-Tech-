from backend.database import invoices


def check_duplicate(invoice):

    # Check 1: Exact file duplicate

    existing = invoices.find_one({
        "file_hash": invoice["file_hash"]
    })

    if existing:

        return {
            "is_duplicate": True,
            "duplicate_type": "EXACT_DUPLICATE",
            "original_invoice_id": str(existing["_id"]),
            "reason": "An identical PDF has already been uploaded."
        }

    # Check 2: Business-level duplicate

    existing = invoices.find_one({

        "vendor_name": invoice["vendor_name"],

        "invoice_number": invoice["invoice_number"]
    })

    if existing:

        return {
            "is_duplicate": True,
            "duplicate_type": "BUSINESS_DUPLICATE",
            "original_invoice_id": str(existing["_id"]),
            "reason": (
                "An invoice with the same vendor "
                "and invoice number already exists."
            )
        }

    # No duplicate found

    return {
        "is_duplicate": False,
        "duplicate_type": None,
        "original_invoice_id": None,
        "reason": None
    }