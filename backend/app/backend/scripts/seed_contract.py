from backend.database import contract_rules
from backend.models import ContractRules


def seed_contract():

    document = {

        "contract_id": "SHARED-001",

        "contract_name": "Shared Vendor Contract Rules",

        "fuel": {
            "max_percentage": 8,
            "description": (
                "Fuel surcharge is capped at "
                "8% of line-haul value."
            )
        },

        "price": {
            "use_po_rate": True,
            "signed_amendment_required": True,
            "description": (
                "The approved PO rate applies. "
                "A change needs a signed PO amendment."
            )
        },

        "quantity": {
            "use_receiver_accepted_quantity": True,
            "damage_disposition_required": True,
            "description": (
                "Compare invoice quantity with "
                "receiver-accepted quantity. Damaged "
                "goods need a recorded disposition."
            )
        },

        "extra_charges": {
            "approval_or_evidence_required": True,
            "description": (
                "An accessorial charge needs PO "
                "approval or supporting evidence."
            )
        },

        "sla": {
            "credit_percentage": 2,
            "period_hours": 24,
            "use_receiver_delivery_time": True,
            "description": (
                "Credit is 2% of line-haul for each "
                "started 24-hour period after the PO "
                "due time, using receiver-confirmed "
                "delivery time."
            )
        },

        "exceptions": {
            "written_approval_required": True,
            "description": (
                "A delay exception needs customer "
                "approval in writing."
            )
        },

        "tax": {
            "gst_percentage": 18,
            "description": (
                "Use 18% GST for this exercise."
            )
        }
    }

    document = ContractRules(**document).model_dump()

    contract_rules.create_index(
        "contract_id",
        unique=True
    )

    contract_rules.update_one(
        {"contract_id": document["contract_id"]},
        {"$set": document},
        upsert=True
    )

    print("Contract rules imported successfully!")

    print(
        "Total contracts:",
        contract_rules.count_documents({})
    )


if __name__ == "__main__":
    seed_contract()