import pymupdf
import json

from pathlib import Path
from datetime import datetime
from decimal import Decimal


def extract_text(file_path):

    with pymupdf.open(file_path) as document:

        text = ""

        for page in document:
            text += page.get_text() + "\n"

    return text


def get_value(lines, field, default=None):

    for i, line in enumerate(lines):

        if line.strip() == field:

            if i + 1 < len(lines):
                return lines[i + 1].strip()

    return default


def parse_money(value):

    if value is None:
        raise ValueError("Required monetary field is missing")

    value = value.replace("INR", "")
    value = value.replace(",", "")
    value = value.strip()

    return float(Decimal(value))


def extract_invoice(file_path):

    text = extract_text(file_path)

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    required_fields = [
        "Vendor",
        "Invoice number",
        "Invoice date",
        "PO number",
        "Shipment ID",
        "Quantity",
        "Unit rate",
        "Line haul",
        "Fuel surcharge",
        "Subtotal",
        "GST",
        "Invoice total"
    ]

    for field in required_fields:

        if get_value(lines, field) is None:
            raise ValueError(f"Missing field: {field}")

    invoice = {

        "vendor_name": get_value(lines, "Vendor"),

        "invoice_number": get_value(
            lines, "Invoice number"
        ),

        "invoice_date": datetime.strptime(
            get_value(lines, "Invoice date"),
            "%d-%b-%Y"
        ),

        "po_number": get_value(lines, "PO number"),

        "shipment_id": get_value(lines, "Shipment ID"),

        "quantity": int(get_value(lines, "Quantity")),

        "unit_rate": parse_money(
            get_value(lines, "Unit rate")
        ),

        "line_haul": parse_money(
            get_value(lines, "Line haul")
        ),

        "fuel_surcharge": parse_money(
            get_value(lines, "Fuel surcharge")
        ),

        "other_charges": parse_money(
            get_value(lines, "Other charge", "0")
        ),

        "subtotal": parse_money(
            get_value(lines, "Subtotal")
        ),

        "gst": parse_money(
            get_value(lines, "GST")
        ),

        "total_amount": parse_money(
            get_value(lines, "Invoice total")
        ),

        "vendor_note": get_value(
            lines, "Vendor note"
        ),

        "intake_note": get_value(
            lines, "Intake note"
        ),

        "file_name": Path(file_path).name,

        "raw_text": text
    }

    return invoice


# Testing the extraction service

if __name__ == "__main__":

    BASE_DIR = Path(__file__).resolve().parent.parent

    invoice_folder = BASE_DIR / "data" / "Invoices"

    pdf_files = sorted(invoice_folder.glob("*.pdf"))

    successful = 0
    failed = 0

    all_invoices = []

    print(f"Total PDFs found: {len(pdf_files)}\n")

    for file_path in pdf_files:

        try:

            invoice = extract_invoice(file_path)

            all_invoices.append(invoice)

            successful += 1

            print(
                f"SUCCESS: {file_path.name} | "
                f"{invoice['vendor_name']} | "
                f"INR {invoice['total_amount']}"
            )

        except Exception as e:

            failed += 1

            print(f"FAILED: {file_path.name} | {e}")

    print("\n---------- EXTRACTION SUMMARY ----------")

    print(f"Total PDFs: {len(pdf_files)}")
    print(f"Successfully extracted: {successful}")
    print(f"Failed: {failed}")

    print("\nAll extracted invoices:\n")

    print(json.dumps(all_invoices, indent=4, default=str))