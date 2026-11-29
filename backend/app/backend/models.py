"""Models for the 4 MongoDB collections.

Every document is passed through its model before it is written,
so this file is the single place that shows the database structure.
"""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel


InvoiceStatus = Literal[
    "PENDING", "PROCESSING", "DUPLICATE", "APPROVAL_READY",
    "NEEDS_REVIEW", "DISPUTED", "APPROVED"
]


# ---------- 1. invoices ----------

class DuplicateDetails(BaseModel):
    is_duplicate: bool
    duplicate_type: str | None = None          # EXACT_DUPLICATE / BUSINESS_DUPLICATE
    original_invoice_id: str | None = None
    reason: str | None = None


class FinancialSummary(BaseModel):
    billed_total: float
    confirmed_disputed_amount: float
    potential_disputed_amount: float
    potential_amount_unknown: bool
    sla_credit: float
    gst_undercharge: float
    duplicate_exposure: float


class HistoryEntry(BaseModel):
    action: str
    user: str
    details: str | None = None
    timestamp: datetime


class Invoice(BaseModel):
    # Extracted from the PDF
    vendor_name: str
    invoice_number: str
    invoice_date: datetime
    po_number: str
    shipment_id: str
    quantity: int
    unit_rate: float
    line_haul: float
    fuel_surcharge: float
    other_charges: float
    subtotal: float
    gst: float
    total_amount: float
    vendor_note: str | None = None
    intake_note: str | None = None
    raw_text: str

    # Added at upload
    file_name: str
    stored_file_name: str
    file_hash: str
    uploaded_at: datetime
    duplicate_details: DuplicateDetails
    status: InvoiceStatus

    # Added later by analysis and user actions
    recommended_status: InvoiceStatus | None = None
    financial_summary: FinancialSummary | None = None
    analyzed_at: datetime | None = None
    dispute: dict | None = None                 # {raised_by, raised_at, comment}
    review_request: dict | None = None          # {comment, requested_documents}
    history: list[HistoryEntry] = []


# ---------- 2. company_dataset ----------

class PurchaseOrder(BaseModel):
    po_number: str
    unit_rate: float
    quantity: int
    due_time: datetime | None


class Shipment(BaseModel):
    shipment_id: str
    received_quantity: int | None
    damaged_quantity: int | None
    carrier_delivery_time: datetime | None
    receiver_delivery_time: datetime | None


class InvoiceReference(BaseModel):
    # Historical values from the Excel file. Not used as truth.
    invoice_number: str
    unit_rate: float
    quantity: int
    line_haul: float
    fuel_surcharge: float
    other_charges: float
    gst: float


class CompanyRecord(BaseModel):
    case_id: str
    vendor_name: str
    purchase_order: PurchaseOrder
    shipment: Shipment
    invoice_reference: InvoiceReference
    record_note: str | None = None


# ---------- 3. contract_rules ----------

class FuelRule(BaseModel):
    max_percentage: float
    description: str


class PriceRule(BaseModel):
    use_po_rate: bool
    signed_amendment_required: bool
    description: str


class QuantityRule(BaseModel):
    use_receiver_accepted_quantity: bool
    damage_disposition_required: bool
    description: str


class ExtraChargesRule(BaseModel):
    approval_or_evidence_required: bool
    description: str


class SLARule(BaseModel):
    credit_percentage: float
    period_hours: int
    use_receiver_delivery_time: bool
    description: str


class ExceptionsRule(BaseModel):
    written_approval_required: bool
    description: str


class TaxRule(BaseModel):
    gst_percentage: float
    description: str


class ContractRules(BaseModel):
    contract_id: str
    contract_name: str
    fuel: FuelRule
    price: PriceRule
    quantity: QuantityRule
    extra_charges: ExtraChargesRule
    sla: SLARule
    exceptions: ExceptionsRule
    tax: TaxRule


# ---------- 4. validation_results ----------

class Finding(BaseModel):
    # The result returned by every validator.
    rule: str
    status: Literal["PASSED", "FAILED", "NEEDS_REVIEW"]
    expected: Any = None
    actual: Any = None
    difference: Any = None
    disputed_amount: float | None
    potential_disputed_amount: float | None    # None = unknown
    reason: str
    contract_clause: str | None = None
    evidence: dict = {}
    missing_documents: list[str] = []


class ValidationResult(BaseModel):
    invoice_id: str
    invoice_number: str
    vendor_name: str
    recommended_status: InvoiceStatus
    decision_reason: str
    findings: list[Finding]
    financial_summary: FinancialSummary
    missing_documents: list[str]
    purchase_order: PurchaseOrder | None = None
    shipment: Shipment | None = None
    record_note: str | None = None
    contract: ContractRules | None = None
    ai: dict                                     # {status, error, explanation, recommendation, dispute_draft, required_documents}
    analyzed_at: datetime
