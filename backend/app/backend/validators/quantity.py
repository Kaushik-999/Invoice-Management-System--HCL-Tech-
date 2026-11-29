from . import to_decimal, money, result


def validate_quantity(invoice, company_record, contract):

    rule = contract["quantity"]
    shipment = company_record["shipment"]

    billed = invoice["quantity"]
    received = shipment["received_quantity"]
    damaged = shipment["damaged_quantity"] or 0
    po_rate = to_decimal(company_record["purchase_order"]["unit_rate"])

    evidence = {
        "billed_quantity": billed,
        "received_quantity": received,
        "damaged_quantity": shipment["damaged_quantity"],
        "record_note": company_record.get("record_note")
    }

    # Missing quantity is unknown, not zero.
    if received is None:
        return result(
            "QUANTITY", "NEEDS_REVIEW",
            "Received quantity is not recorded, so the billed quantity cannot be checked.",
            clause=rule["description"], actual=billed,
            potential=None, evidence=evidence,
            missing=["Receiver-confirmed goods receipt / proof of delivery"]
        )

    if billed <= received:
        return result(
            "QUANTITY", "PASSED",
            "Billed quantity matches the received quantity.",
            clause=rule["description"],
            expected=received, actual=billed, difference=0,
            evidence=evidence
        )

    extra_units = billed - received

    # Damaged units are not automatically rejected: they need a disposition.
    damaged_units = min(extra_units, damaged)
    missing_units = extra_units - damaged_units

    confirmed = missing_units * po_rate
    potential = damaged_units * po_rate

    if damaged_units > 0:
        return result(
            "QUANTITY", "NEEDS_REVIEW",
            f"Billed {billed} units but only {received} were accepted. "
            f"{damaged_units} damaged units have no disposition record.",
            clause=rule["description"],
            expected=received, actual=billed, difference=extra_units,
            disputed=confirmed, potential=potential, evidence=evidence,
            missing=["Damage disposition or credit record"]
        )

    return result(
        "QUANTITY", "FAILED",
        f"Billed {billed} units but only {received} were received.",
        clause=rule["description"],
        expected=received, actual=billed, difference=extra_units,
        disputed=confirmed, evidence=evidence
    )
