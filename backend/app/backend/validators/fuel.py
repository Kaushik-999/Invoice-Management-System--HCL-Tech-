from . import to_decimal, money, result


def validate_fuel(invoice, contract):

    rule = contract["fuel"]

    line_haul = to_decimal(invoice["line_haul"])
    fuel = to_decimal(invoice["fuel_surcharge"])

    allowed = line_haul * to_decimal(rule["max_percentage"]) / 100
    excess = fuel - allowed

    evidence = {
        "line_haul": money(line_haul),
        "max_percentage": rule["max_percentage"],
        "billed_fuel_surcharge": money(fuel)
    }

    if excess > 0:
        return result(
            "FUEL_SURCHARGE", "FAILED",
            f"Fuel surcharge is INR {money(excess)} above the allowed limit.",
            clause=rule["description"],
            expected=money(allowed), actual=money(fuel), difference=money(excess),
            disputed=excess, evidence=evidence
        )

    return result(
        "FUEL_SURCHARGE", "PASSED",
        "Fuel surcharge is within the allowed limit.",
        clause=rule["description"],
        expected=money(allowed), actual=money(fuel), difference=0.0,
        evidence=evidence
    )
