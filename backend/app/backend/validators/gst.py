from . import to_decimal, money, result


def validate_gst(invoice, contract):

    rule = contract["tax"]

    subtotal = to_decimal(invoice["subtotal"])
    billed_gst = to_decimal(invoice["gst"])

    expected = subtotal * to_decimal(rule["gst_percentage"]) / 100
    difference = billed_gst - expected

    evidence = {
        "subtotal": money(subtotal),
        "gst_percentage": rule["gst_percentage"]
    }

    if abs(difference) < to_decimal("0.01"):
        return result(
            "GST", "PASSED", "GST is correct.",
            clause=rule["description"],
            expected=money(expected), actual=money(billed_gst), difference=0.0,
            evidence=evidence
        )

    if difference > 0:
        return result(
            "GST", "FAILED", f"GST is overcharged by INR {money(difference)}.",
            clause=rule["description"],
            expected=money(expected), actual=money(billed_gst), difference=money(difference),
            disputed=difference, evidence=evidence
        )

    # Undercharged tax is not money we can recover; the vendor must reissue.
    evidence["gst_undercharge"] = money(-difference)

    return result(
        "GST", "FAILED",
        f"GST is undercharged by INR {money(-difference)}. A corrected tax invoice is needed.",
        clause=rule["description"],
        expected=money(expected), actual=money(billed_gst), difference=money(difference),
        evidence=evidence
    )
