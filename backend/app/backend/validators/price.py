from . import to_decimal, money, result


def validate_price(invoice, company_record, contract):

    rule = contract["price"]

    po_rate = to_decimal(company_record["purchase_order"]["unit_rate"])
    billed_rate = to_decimal(invoice["unit_rate"])

    evidence = {
        "po_unit_rate": money(po_rate),
        "invoiced_unit_rate": money(billed_rate),
        "vendor_note": invoice.get("vendor_note")
    }

    if billed_rate <= po_rate:
        return result(
            "UNIT_PRICE", "PASSED",
            "Unit rate matches the approved PO rate.",
            clause=rule["description"],
            expected=money(po_rate), actual=money(billed_rate), difference=0.0,
            evidence=evidence
        )

    # Higher rate needs a signed PO amendment. A vendor note is not proof,
    # so we ask for the document instead of deciding ourselves.
    extra = (billed_rate - po_rate) * invoice["quantity"]

    return result(
        "UNIT_PRICE", "NEEDS_REVIEW",
        f"Unit rate is higher than the PO rate and no signed PO amendment "
        f"is on file. Possible overbilling: INR {money(extra)}.",
        clause=rule["description"],
        expected=money(po_rate), actual=money(billed_rate),
        difference=money(billed_rate - po_rate),
        potential=extra, evidence=evidence,
        missing=["Signed PO amendment for the revised unit rate"]
    )
