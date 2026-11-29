import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

function Disputes() {
  const [invoices, setInvoices] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/disputes")
      .then((res) => {
        setInvoices(res.data.disputes);
      })
      .catch(() => setError("Unable to load disputes"));
  }, []);

  return (
    <div>

      <h1 className="text-2xl font-bold">
        Dispute Management
      </h1>

      <p className="text-gray-500 mb-6">
        Review disputed invoices and invoices awaiting evidence.
      </p>

      {error && <p>{error}</p>}

      <div className="bg-white border border-gray-200 rounded-xl overflow-x-auto">

        <table className="w-full text-left text-sm">

          <thead className="bg-slate-100">

            <tr>
              <th className="p-4">Invoice Number</th>
              <th className="p-4">Vendor</th>
              <th className="p-4">Status</th>
              <th className="p-4">Issues</th>
              <th className="p-4">Confirmed / Potential / SLA</th>
              <th className="p-4">Action</th>
            </tr>

          </thead>

          <tbody>

            {invoices.map((invoice) => (

              <tr key={invoice._id} className="border-t border-gray-200">

                <td className="p-4">
                  {invoice.invoice_number}
                </td>

                <td className="p-4">
                  {invoice.vendor_name}
                </td>

                <td className="p-4 text-red-600">
                  {invoice.status.replace("_", " ")}
                  <span className="block text-xs text-gray-500">
                    {invoice.status === "DISPUTED"
                      ? invoice.dispute_raised_by_user
                        ? "Raised by user"
                        : "Recommended"
                      : "Evidence requested"}
                  </span>
                </td>

                <td className="p-4">
                  {invoice.failed_rules.join(", ")}
                </td>

                <td className="p-4">
                  ₹{invoice.financial_summary?.confirmed_disputed_amount ?? 0}
                  {" / "}
                  {invoice.financial_summary?.potential_amount_unknown
                    ? "Unknown"
                    : `₹${invoice.financial_summary?.potential_disputed_amount ?? 0}`}
                  {" / "}
                  ₹{invoice.financial_summary?.sla_credit ?? 0}
                </td>

                <td className="p-4">

                  <Link
                    to={`/invoices/${invoice._id}`}
                    className="text-blue-600"
                  >
                    Review
                  </Link>

                </td>

              </tr>

            ))}

          </tbody>

        </table>

        {invoices.length === 0 && !error && (
          <p className="p-6 text-center text-gray-500">
            No disputed invoices or invoices awaiting evidence.
          </p>
        )}

      </div>

    </div>
  );
}

export default Disputes;