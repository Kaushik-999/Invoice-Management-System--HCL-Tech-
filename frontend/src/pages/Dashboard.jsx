import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  FileText,
  CheckCircle,
  AlertTriangle,
  Clock
} from "lucide-react";

import StatCard from "../components/StatCard";
import api from "../services/api";

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/dashboard")
      .then((response) => {
        setStats(response.data);
      })
      .catch(() => {
        setError("Unable to load invoice data.");
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const inr = (value) =>
    `₹${Number(value || 0).toLocaleString("en-IN")}`;

  if (loading) {
    return <p>Loading dashboard...</p>;
  }

  if (error) {
    return <p className="text-red-600">{error}</p>;
  }

  const invoices = stats.recent_invoices;
  const total = stats.total_submissions;

  return (
    <div>

      <h1 className="text-xl sm:text-2xl font-bold">
        Operations Dashboard
      </h1>

      <p className="text-gray-500 mt-1 mb-6">
        Monitor invoices and resolve discrepancies.
      </p>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 sm:gap-5 mt-6">

        <StatCard
          title={`Total Submissions (${stats.unique_invoices} unique)`}
          value={total}
          icon={<FileText size={22} />}
          color="bg-blue-100 text-blue-600"
        />

        <StatCard
          title="Approved"
          value={`${stats.approved} / ${stats.approval_ready} ready`}
          icon={<CheckCircle size={22} />}
          color="bg-green-100 text-green-600"
        />

        <StatCard
          title="Disputed / Duplicate"
          value={stats.disputed + stats.duplicate}
          icon={<AlertTriangle size={22} />}
          color="bg-red-100 text-red-600"
        />

        <StatCard
          title="Pending / Needs Review"
          value={stats.pending + stats.needs_review}
          icon={<Clock size={22} />}
          color="bg-yellow-100 text-yellow-600"
        />

      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 sm:gap-5 mt-6">

        <StatCard
          title="Total Billed (unique)"
          value={inr(stats.total_billed_amount)}
          icon={<FileText size={22} />}
          color="bg-blue-100 text-blue-600"
        />

        <StatCard
          title="Confirmed Disputed"
          value={inr(stats.confirmed_disputed_amount)}
          icon={<AlertTriangle size={22} />}
          color="bg-red-100 text-red-600"
        />

        <StatCard
          title="Potential Disputed"
          value={inr(stats.potential_disputed_amount)}
          icon={<AlertTriangle size={22} />}
          color="bg-yellow-100 text-yellow-600"
        />

        <StatCard
          title="SLA Credits"
          value={inr(stats.sla_credit)}
          icon={<Clock size={22} />}
          color="bg-green-100 text-green-600"
        />

      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mt-6">

        <div className="bg-white rounded-xl border border-gray-200 p-6">

          <h2 className="font-semibold text-lg mb-4">
            Invoice Status
          </h2>

          {[
            ["Approved", stats.approved, "bg-green-500"],
            ["Approval Ready", stats.approval_ready, "bg-green-300"],
            ["Needs Review", stats.needs_review, "bg-yellow-500"],
            ["Pending", stats.pending, "bg-slate-400"],
            ["Disputed", stats.disputed, "bg-orange-500"],
            ["Duplicate", stats.duplicate, "bg-red-500"]
          ].map(([name, value, color]) => (

            <div key={name} className="mb-5">

              <div className="flex justify-between mb-2 text-sm">
                <span>{name}</span>
                <span>{value}</span>
              </div>

              <div className="bg-gray-100 h-3 rounded-full">
                <div
                  className={`h-3 rounded-full ${color}`}
                  style={{
                    width: total
                      ? `${value / total * 100}%`
                      : "0%"
                  }}
                />
              </div>

            </div>

          ))}

        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-6">

          <h2 className="font-semibold text-lg mb-4">
            Invoice Validation Checks
          </h2>

          {[
            "Duplicate invoice",
            "Quantity mismatch",
            "Unit price mismatch",
            "Fuel surcharge",
            "Additional charges",
            "Delivery SLA violation",
            "GST and total amount"
          ].map((issue) => (
            <div
              key={issue}
              className="flex items-center gap-3 py-3 border-b border-gray-100"
            >
              <FileText
                size={18}
                className="text-blue-500"
              />

              <span>{issue}</span>
            </div>
          ))}

        </div>

      </div>

      <div className="bg-white rounded-xl border border-gray-200 mt-6">

        <div className="p-5 flex justify-between">
          <h2 className="text-lg font-semibold">
            Recent Invoices
          </h2>

          <Link
            to="/invoices"
            className="text-blue-600 text-sm"
          >
            View All
          </Link>
        </div>

        <div className="overflow-x-auto">

          <table className="w-full text-sm text-left">

            <thead className="bg-slate-50 text-gray-600">
              <tr>
                <th className="p-4">Invoice No.</th>
                <th className="p-4">Vendor</th>
                <th className="p-4">Amount</th>
                <th className="p-4">Status</th>
                <th className="p-4">Action</th>
              </tr>
            </thead>

            <tbody>

              {invoices.map((invoice) => (

                <tr
                  key={invoice._id}
                  className="border-t border-gray-100"
                >

                  <td className="p-4">
                    {invoice.invoice_number}
                  </td>

                  <td className="p-4">
                    {invoice.vendor_name}
                  </td>

                  <td className="p-4">
                    ₹{invoice.total_amount}
                  </td>

                  <td className="p-4">
                    {invoice.status.replace("_", " ")}
                  </td>

                  <td className="p-4">

                    <Link
                      to={`/invoices/${invoice._id}`}
                      className="text-blue-600"
                    >
                      View Details
                    </Link>

                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

        {invoices.length === 0 && (
          <p className="p-5 text-gray-500">
            No invoices available.
          </p>
        )}

      </div>

    </div>
  );
}

export default Dashboard;