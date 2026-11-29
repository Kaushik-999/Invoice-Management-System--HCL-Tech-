import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../services/api";

const USER = localStorage.getItem("user") || "Accounts Payable user";

function formatValue(value) {
  if (value === null || value === undefined) return "Not available";
  if (typeof value === "number") return value.toLocaleString("en-IN");
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

function InvoiceDetails() {
  const { id } = useParams();

  const [invoice, setInvoice] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [comment, setComment] = useState("");

  useEffect(() => {
    api.get(`/invoices/${id}`)
      .then((res) => setInvoice(res.data))
      .catch(() => setError("Invoice could not be loaded"));

    // Show a stored analysis if the invoice was analysed before.
    api.get(`/invoices/${id}/analysis`)
      .then((res) => setAnalysis(res.data))
      .catch(() => {});
  }, [id]);

  async function reloadInvoice() {
    const res = await api.get(`/invoices/${id}`);
    setInvoice(res.data);
  }

  async function analyseInvoice() {
    setLoading(true);
    setError("");
    setMessage("");

    try {
      const res = await api.post(`/invoices/${id}/analyze`);
      setAnalysis(res.data);
      await reloadInvoice();
    } catch (err) {
      setError(err.response?.data?.detail || "Invoice analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  async function runAction(action) {
    setError("");
    setMessage("");

    try {
      const res = await api.post(`/invoices/${id}/${action}`, {
        performed_by: USER,
        comment: comment || null
      });

      setInvoice(res.data);
      setMessage(`Invoice status updated to ${res.data.status}`);
      setComment("");
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to update invoice status");
    }
  }

  if (!invoice) {
    return <p>{error || "Loading invoice..."}</p>;
  }

  const fields = [
    ["Vendor", invoice.vendor_name],
    ["Invoice Number", invoice.invoice_number],
    ["Invoice Date", invoice.invoice_date?.slice(0, 10)],
    ["PO Number", invoice.po_number],
    ["Shipment ID", invoice.shipment_id],
    ["Quantity", invoice.quantity],
    ["Unit Rate", invoice.unit_rate],
    ["Line Haul", invoice.line_haul],
    ["Fuel Surcharge", invoice.fuel_surcharge],
    ["Other Charge", invoice.other_charges],
    ["Subtotal", invoice.subtotal],
    ["GST", invoice.gst],
    ["Total Amount", invoice.total_amount],
    ["Status", invoice.status],
    ["Vendor Note", invoice.vendor_note],
    ["Intake Note", invoice.intake_note]
  ];

  const summary = analysis?.financial_summary;
  const ai = analysis?.ai;

  return (
    <div>

      <Link to="/invoices" className="text-blue-600">
        ← Back to Invoices
      </Link>

      <h1 className="text-2xl font-bold my-5">
        Invoice {invoice.invoice_number}
      </h1>

      <div className="bg-white border border-gray-200 rounded-xl p-6">

        <h2 className="text-lg font-semibold mb-5">
          Invoice Information
        </h2>

        <div className="grid grid-cols-2 lg:grid-cols-3 gap-6">

          {fields.map(([label, value]) => (

            <div key={label}>

              <p className="text-sm text-gray-500">
                {label}
              </p>

              <p className="font-medium mt-1">
                {value ?? "Not available"}
              </p>

            </div>

          ))}

        </div>

      </div>

      <div className="mt-6">

        <button
          onClick={analyseInvoice}
          disabled={loading || invoice.status === "APPROVED"}
          className="bg-blue-600 text-white px-5 py-3 rounded-lg disabled:opacity-50"
        >
          {loading ? "Analysing..." : analysis ? "Re-analyse Invoice" : "Analyse Invoice"}
        </button>

      </div>

      {error && (
        <p className="text-red-600 mt-4">{error}</p>
      )}

      {analysis && (

        <div className="bg-white rounded-xl border border-gray-200 p-6 mt-6">

          <h2 className="text-xl font-semibold mb-4">
            Analysis Result
          </h2>

          {summary && (
            <div className="grid grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
              {[
                ["Billed Total", summary.billed_total],
                ["Confirmed Disputed", summary.confirmed_disputed_amount],
                ["Potential Disputed", summary.potential_amount_unknown
                  ? `${summary.potential_disputed_amount} + unknown`
                  : summary.potential_disputed_amount],
                ["SLA Credit", summary.sla_credit],
                ["GST Undercharge", summary.gst_undercharge],
                ["Duplicate Exposure", summary.duplicate_exposure]
              ].map(([label, value]) => (
                <div key={label} className="bg-slate-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-500">{label}</p>
                  <p className="font-semibold mt-1">₹{formatValue(value)}</p>
                </div>
              ))}
            </div>
          )}

          {analysis.findings.map((finding, index) => (

            <div
              key={index}
              className="border rounded-lg p-4 mb-4"
            >

              <h3 className="font-semibold">
                {finding.rule.replaceAll("_", " ")}
              </h3>

              <p className={`text-sm mt-2 ${
                finding.status === "PASSED"
                  ? "text-green-600"
                  : finding.status === "FAILED"
                  ? "text-red-600"
                  : "text-yellow-600"
              }`}>
                Result: {finding.status.replace("_", " ")}
              </p>

              <p className="text-gray-600 mt-2">
                {finding.reason}
              </p>

              {finding.status !== "PASSED" && (
                <p className="text-sm mt-2">
                  Expected: {formatValue(finding.expected)} | Actual: {formatValue(finding.actual)}
                  {" | "}Disputed: ₹{formatValue(finding.disputed_amount)}
                  {" | "}Potential: {finding.potential_disputed_amount === null
                    ? "Unknown"
                    : `₹${formatValue(finding.potential_disputed_amount)}`}
                </p>
              )}

              {finding.contract_clause && (
                <p className="text-sm text-gray-500 mt-2">
                  Contract: {finding.contract_clause}
                </p>
              )}

              <div className="text-sm text-blue-600 mt-2">
                Evidence:{" "}
                {Object.entries(finding.evidence)
                  .filter(([, value]) => value !== null && value !== undefined)
                  .map(([key, value]) => `${key.replaceAll("_", " ")}: ${formatValue(value)}`)
                  .join(" | ")}
              </div>

              {finding.missing_documents.length > 0 && (
                <p className="text-sm text-red-600 mt-2">
                  Missing documents: {finding.missing_documents.join(", ")}
                </p>
              )}

            </div>

          ))}

          <div className="bg-slate-50 p-4 rounded-lg">

            <h3 className="font-semibold">
              Recommendation
            </h3>

            <p>
              {analysis.recommended_status.replace("_", " ")}: {analysis.decision_reason}
            </p>

            {ai?.recommendation && (
              <p className="mt-2 text-gray-600">{ai.recommendation}</p>
            )}

          </div>

          <div className="bg-slate-50 p-4 rounded-lg mt-4">

            <h3 className="font-semibold">
              AI Explanation and Dispute Draft
            </h3>

            {ai?.status === "AVAILABLE" ? (
              <>
                <p className="mt-2">{ai.explanation}</p>

                {ai.required_documents.length > 0 && (
                  <p className="text-sm text-gray-600 mt-2">
                    Requested documents: {ai.required_documents.join(", ")}
                  </p>
                )}

                <pre className="whitespace-pre-wrap font-sans text-sm bg-white border rounded-lg p-4 mt-3">
                  {ai.dispute_draft}
                </pre>
              </>
            ) : (
              <p className="text-yellow-600 mt-2">
                AI {ai?.status || "UNAVAILABLE"}: {ai?.error || "No AI output."}
                {" "}Deterministic validation results above are unaffected.
              </p>
            )}

          </div>

          <textarea
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="Comment (required to approve an invoice that needs review)"
            className="w-full border rounded-lg p-3 mt-5"
          />

          <div className="flex flex-wrap gap-3 mt-3">

            <button
              onClick={() => runAction("approve")}
              className="bg-green-600 text-white px-4 py-2 rounded-lg"
            >
              Approve
            </button>

            <button
              onClick={() => runAction("dispute")}
              className="bg-red-600 text-white px-4 py-2 rounded-lg"
            >
              Raise Dispute
            </button>

            <button
              onClick={() => runAction("review")}
              className="bg-yellow-500 text-white px-4 py-2 rounded-lg"
            >
              Human Review
            </button>

          </div>

          {message && (
            <p className="text-green-600 mt-4">
              {message}
            </p>
          )}

        </div>

      )}

    </div>
  );
}

export default InvoiceDetails;
