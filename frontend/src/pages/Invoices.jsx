import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

function Invoices() {
  const [invoices, setInvoices] = useState([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("All");
  const [error, setError] = useState("");
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");

  function loadInvoices() {
    api.get("/invoices")
      .then((res) => setInvoices(res.data.invoices))
      .catch(() => setError("Unable to load invoices"));
  }

  useEffect(() => {
    loadInvoices();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function uploadInvoice(e) {
    e.preventDefault();
    if (!file) return;

    setUploading(true);
    setError("");
    setMessage("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await api.post("/invoices/upload", formData);
      const uploaded = res.data.invoice;
      setMessage(
        `Uploaded ${uploaded.invoice_number} with status ${uploaded.status}` +
        (uploaded.duplicate_details?.reason
          ? `: ${uploaded.duplicate_details.reason}`
          : "")
      );
      setFile(null);
      e.target.reset();
      loadInvoices();
    } catch (err) {
      setError(err.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  const filteredInvoices = invoices.filter((invoice) => {

    const text = search.toLowerCase();

    const matchSearch =
      invoice.invoice_number.toLowerCase().includes(text) ||
      invoice.vendor_name.toLowerCase().includes(text);

    const matchStatus =
      status === "All" || invoice.status === status;

    return matchSearch && matchStatus;
  });

  return (
    <div>

      <h1 className="text-2xl font-bold">
        Invoice Management
      </h1>

      <p className="text-gray-500 mb-6">
        View and manage vendor invoices.
      </p>

      <div className="bg-white p-5 rounded-xl border border-gray-200">

        <form
          onSubmit={uploadInvoice}
          className="flex flex-col sm:flex-row gap-3 mb-5"
        >
          <input
            type="file"
            accept="application/pdf"
            onChange={(e) => setFile(e.target.files[0])}
            className="border rounded-lg p-3 w-full sm:flex-1"
          />

          <button
            type="submit"
            disabled={!file || uploading}
            className="bg-blue-600 text-white px-5 py-3 rounded-lg disabled:opacity-50"
          >
            {uploading ? "Uploading..." : "Upload Invoice"}
          </button>
        </form>

        {message && (
          <p className="text-green-600 mb-4">{message}</p>
        )}

        <div className="flex flex-col sm:flex-row gap-3 mb-5">

          <input
            type="text"
            placeholder="Search invoice or vendor"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="border rounded-lg p-3 w-full sm:flex-1"
          />

          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="border rounded-lg p-3 w-full sm:w-44"
          >
            <option>All</option>
            <option>PENDING</option>
            <option>APPROVAL_READY</option>
            <option>NEEDS_REVIEW</option>
            <option>DISPUTED</option>
            <option>DUPLICATE</option>
            <option>APPROVED</option>
          </select>

        </div>
        {error && (
          <p className="text-red-500">{error}</p>
        )}

        <div className="overflow-x-auto">

          <table className="w-full text-left text-sm">

            <thead className="bg-slate-100">

              <tr>
                <th className="p-3">Invoice No.</th>
                <th className="p-3">Vendor</th>
                <th className="p-3">PO Number</th>
                <th className="p-3">Amount</th>
                <th className="p-3">Status</th>
                <th className="p-3">Action</th>
              </tr>

            </thead>

            <tbody>

              {filteredInvoices.map((invoice) => (

                <tr key={invoice._id} className="border-b border-gray-200">

                  <td className="p-3">{invoice.invoice_number}</td>
                  <td className="p-3">{invoice.vendor_name}</td>
                  <td className="p-3">{invoice.po_number}</td>
                  <td className="p-3">₹{invoice.total_amount}</td>

                  <td className="p-3">

                    <span className={`px-3 py-1 rounded-full text-xs ${
                      invoice.status === "APPROVED" ||
                      invoice.status === "APPROVAL_READY"
                        ? "bg-green-100 text-green-700"
                        : invoice.status === "PENDING" ||
                          invoice.status === "NEEDS_REVIEW"
                        ? "bg-yellow-100 text-yellow-700"
                        : "bg-red-100 text-red-700"
                    }`}>
                      {invoice.status.replace("_", " ")}
                    </span>

                  </td>

                  <td className="p-3">

                    <Link
                      to={`/invoices/${invoice._id}`}
                      className="text-blue-600"
                    >
                      View
                    </Link>

                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

        {filteredInvoices.length === 0 && (
          <p className="text-center text-gray-500 p-5">
            No invoices found.
          </p>
        )}

      </div>

    </div>
  );
}

export default Invoices;