from . import to_decimal, money, result


def validate_total(invoice):

    quantity = to_decimal(invoice["quantity"])
    unit_rate = to_decimal(invoice["unit_rate"])
    line_haul = to_decimal(invoice["line_haul"])
    fuel = to_decimal(invoice["fuel_surcharge"])
    other = to_decimal(invoice.get("other_charges") or 0)
    subtotal = to_decimal(invoice["subtotal"])
    gst = to_decimal(invoice["gst"])
    total = to_decimal(invoice["total_amount"])

    problems = []

    if abs(quantity * unit_rate - line_haul) >= to_decimal("0.01"):
        problems.append("quantity x unit rate does not equal line-haul")

    if abs(line_haul + fuel + other - subtotal) >= to_decimal("0.01"):
        problems.append("line-haul + fuel + other charges does not equal subtotal")

    if abs(subtotal + gst - total) >= to_decimal("0.01"):
        problems.append("subtotal + GST does not equal invoice total")

    correct_total = quantity * unit_rate + fuel + other + gst

    evidence = {"correct_total": money(correct_total), "billed_total": money(total)}

    if not problems:
        return result(
            "INVOICE_ARITHMETIC", "PASSED", "Invoice arithmetic is correct.",
            expected=money(correct_total), actual=money(total), difference=0.0,
            evidence=evidence
        )

    overbilled = max(total - correct_total, 0)

    return result(
        "INVOICE_ARITHMETIC", "FAILED",
        "Arithmetic error: " + "; ".join(problems) + ".",
        expected=money(correct_total), actual=money(total),
        difference=money(total - correct_total),
        disputed=overbilled, evidence=evidence
    )
