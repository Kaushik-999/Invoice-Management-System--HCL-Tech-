from . import to_decimal, money, result


def validate_charges(invoice, company_record, contract):

    rule = contract["extra_charges"]

    other = to_decimal(invoice.get("other_charges") or 0)

    evidence = {
        "other_charges": money(other),
        "vendor_note": invoice.get("vendor_note"),
        "record_note": company_record.get("record_note")
    }

    if other == 0:
        return result(
            "ADDITIONAL_CHARGES", "PASSED",
            "No additional charges billed.",
            clause=rule["description"],
            expected=0.0, actual=0.0, difference=0.0,
            evidence=evidence
        )

    # The PO record has no approved extra charges, and no evidence is on file.
    return result(
        "ADDITIONAL_CHARGES", "NEEDS_REVIEW",
        f"Additional charge of INR {money(other)} has no PO approval or supporting evidence.",
        clause=rule["description"],
        expected=0.0, actual=money(other), difference=money(other),
        potential=other, evidence=evidence,
        missing=["PO approval or supporting evidence for the additional charge"]
    )
