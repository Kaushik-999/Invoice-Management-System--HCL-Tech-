from backend.database import (
    company_dataset,
    contract_rules
)


def match_invoice(invoice):

    # Step 1: Find corresponding company records

    records = list(company_dataset.find(
        {
            "vendor_name": invoice["vendor_name"],

            "purchase_order.po_number":
                invoice["po_number"],

            "shipment.shipment_id":
                invoice["shipment_id"]
        },
        {"_id": 0}
    ).limit(2))

    # Step 2: Handle missing company record

    if not records:

        return {
            "matched": False,
            "status": "NEEDS_REVIEW",
            "reason": (
                "No matching purchase order and "
                "shipment record found."
            ),
            "company_record": None,
            "contract": None
        }

    # Step 3: Handle ambiguous matches

    if len(records) > 1:

        return {
            "matched": False,
            "status": "NEEDS_REVIEW",
            "reason": "Multiple matching company records found.",
            "company_record": None,
            "contract": None
        }

    company_record = records[0]

    # Step 4: Retrieve shared contract

    contract = contract_rules.find_one(
        {"contract_id": "SHARED-001"},
        {"_id": 0}
    )

    # Step 5: Handle missing contract

    if contract is None:

        return {
            "matched": False,
            "status": "NEEDS_REVIEW",
            "reason": "Applicable contract rules not found.",
            "company_record": company_record,
            "contract": None
        }

    # Step 6: Return combined evidence

    return {
        "matched": True,
        "status": "MATCHED",
        "reason": None,
        "company_record": company_record,
        "contract": contract
    }


# Testing the matching service

if __name__ == "__main__":

    import json

    invoice = {
        "vendor_name": "Delta Freight",
        "invoice_number": "DF-220",
        "po_number": "PO-604",
        "shipment_id": "SH-704"
    }

    result = match_invoice(invoice)

    print(json.dumps(
        result,
        indent=4,
        default=str
    ))