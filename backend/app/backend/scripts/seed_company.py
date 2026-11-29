import pandas as pd

from pathlib import Path
from datetime import datetime

from backend.database import company_dataset
from backend.models import CompanyRecord


BASE_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = BASE_DIR / "data" / "Vendor_PO_Shipment_Data.xlsx"


def parse_int(value):

    if pd.isna(value):
        return None

    return int(value)


def parse_datetime(value):

    if pd.isna(value):
        return None

    if str(value).strip().lower() in ["", "not recorded"]:
        return None

    return datetime.strptime(
        str(value).strip(),
        "%d-%b-%Y %H:%M"
    )


def seed_company():

    df = pd.read_excel(FILE_PATH)

    company_dataset.create_index(
        "case_id",
        unique=True
    )

    for _, row in df.iterrows():

        document = {

            "case_id": row["Case_ID"],

            "vendor_name": row["Vendor"],

            "purchase_order": {

                "po_number": row["PO_No"],

                "unit_rate": float(row["PO_Unit_Rate_INR"]),

                "quantity": int(row["PO_Qty"]),

                "due_time": parse_datetime(
                    row["PO_Due_Time"]
                )
            },

            "shipment": {

                "shipment_id": row["Shipment_ID"],

                "received_quantity": parse_int(
                    row["Received_Qty"]
                ),

                "damaged_quantity": parse_int(
                    row["Damaged_Qty"]
                ),

                "carrier_delivery_time": parse_datetime(
                    row["Carrier_Delivery_Time"]
                ),

                "receiver_delivery_time": parse_datetime(
                    row["Receiver_Delivery_Time"]
                )
            },

            "invoice_reference": {

                "invoice_number": row["Invoice_No"],

                "unit_rate": float(row["Invoice_Unit_Rate_INR"]),

                "quantity": int(row["Invoice_Qty"]),

                "line_haul": float(row["Line_Haul_INR"]),

                "fuel_surcharge": float(row["Fuel_INR"]),

                "other_charges": float(row["Other_Charge_INR"]),

                "gst": float(row["GST_On_Invoice_INR"])
            },

            "record_note": (
                None if pd.isna(row["Record_Note"])
                else str(row["Record_Note"])
            )
        }

        document = CompanyRecord(**document).model_dump()

        company_dataset.update_one(

            {"case_id": document["case_id"]},

            {"$set": document},

            upsert=True
        )

        print(f"Imported: {document['case_id']} - {document['vendor_name']}")

    print("\nCompany dataset imported successfully!")

    print(
        "Total documents:",
        company_dataset.count_documents({})
    )


if __name__ == "__main__":
    seed_company()
