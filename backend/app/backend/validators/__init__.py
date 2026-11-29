from decimal import Decimal


def to_decimal(value):
    return Decimal(str(value))


def money(value):
    # Round to 2 decimals. None means "unknown".
    if value is None:
        return None
    return float(round(Decimal(value), 2))


def result(rule, status, reason, clause=None, expected=None, actual=None,
           difference=None, disputed=0, potential=0, evidence=None, missing=None):
    # Every validator returns this same structure.
    return {
        "rule": rule,
        "status": status,
        "expected": expected,
        "actual": actual,
        "difference": difference,
        "disputed_amount": money(disputed),
        "potential_disputed_amount": money(potential),
        "reason": reason,
        "contract_clause": clause,
        "evidence": evidence or {},
        "missing_documents": missing or []
    }
