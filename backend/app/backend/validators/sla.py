import math

from . import to_decimal, money, result


def validate_sla(invoice, company_record, contract):

    rule = contract["sla"]
    clause = rule["description"] + " " + contract["exceptions"]["description"]

    due = company_record["purchase_order"]["due_time"]
    delivered = company_record["shipment"]["receiver_delivery_time"]
    carrier = company_record["shipment"]["carrier_delivery_time"]

    # Carrier time is only shown as context. The contract uses receiver time.
    evidence = {
        "po_due_time": due,
        "receiver_delivery_time": delivered,
        "carrier_delivery_time": carrier,
        "vendor_note": invoice.get("vendor_note"),
        "sla_credit": 0.0
    }

    if due is None or delivered is None:
        return result(
            "DELIVERY_SLA", "NEEDS_REVIEW",
            "Receiver-confirmed delivery time is missing, so the SLA cannot be checked.",
            clause=clause, potential=None, evidence=evidence,
            missing=["Receiver-confirmed delivery time (signed POD)"]
        )

    delay_hours = (delivered - due).total_seconds() / 3600

    if delay_hours <= 0:
        return result(
            "DELIVERY_SLA", "PASSED", "Delivered on time.",
            clause=clause, expected=due, actual=delivered, difference=0,
            evidence=evidence
        )

    # Every started 24-hour period counts (ceiling division).
    periods = math.ceil(delay_hours / rule["period_hours"])
    percentage = periods * to_decimal(rule["credit_percentage"])
    credit = to_decimal(invoice["line_haul"]) * percentage / 100

    evidence["delay_hours"] = round(delay_hours, 2)
    evidence["started_periods"] = periods
    evidence["credit_percentage"] = float(percentage)
    evidence["sla_credit"] = money(credit)

    # No written customer approval exists in our data, so any exception
    # claimed in the notes is not accepted.
    return result(
        "DELIVERY_SLA", "FAILED",
        f"Delivered {round(delay_hours, 2)} hours late ({periods} started periods). "
        f"SLA credit is {float(percentage)}% of line-haul = INR {money(credit)}. "
        "No written customer approval for a delay exception is on file.",
        clause=clause, expected=due, actual=delivered,
        difference=round(delay_hours, 2), evidence=evidence
    )
